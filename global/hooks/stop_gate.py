#!/usr/bin/env python3
"""Stop hook: (A) quality gate, (B) night-shift keep-going.

(A) If the project has .claude/quality-gate.json ({"commands": ["cd backend && uv run pytest -q", ...]})
    and there are uncommitted changes, run the commands. On failure, block the stop and hand Claude the error tail.
    Only once per stop sequence (stop_hook_active) to avoid loops.
(B) If .claude/night-shift.json has {"enabled": true, "until": "M2"}, keep Claude working while ready tasks remain
    and progress is being made. Stops after 3 continuation attempts with no new completed task (no runaway).
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hf_common import notify, parse_todo, project_dir, read_input, ready_tasks, run  # noqa: E402

MAX_IDLE = 3            # consecutive no-progress stops...
MIN_IDLE_SECONDS = 1800  # ...AND at least 30 min without a newly finished task before giving up


def block(reason: str) -> None:
    print(json.dumps({"decision": "block", "reason": reason[:9000]}))
    sys.exit(0)


def quality_gate(root: Path, active: bool) -> None:
    cfg_file = root / ".claude" / "quality-gate.json"
    if active or not cfg_file.exists():
        return
    _, dirty = run(["git", "status", "--porcelain"], cwd=root, timeout=10)
    if not dirty.strip():
        return
    cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
    for item in cfg.get("commands", []):
        # item: "shell command" or {"dir": "backend", "requires": "pyproject.toml", "cmd": "uv run pytest -q -x"}
        if isinstance(item, dict):
            where = root / item.get("dir", ".")
            if item.get("requires") and not (where / item["requires"]).exists():
                continue  # that part of the project doesn't exist yet
            cmd, cwd = item["cmd"], where
        else:
            cmd, cwd = item, root
        code, out = run(cmd, cwd=cwd, timeout=int(cfg.get("timeout", 300)), shell=True)
        if code != 0:
            block(f"Quality gate failed: `{cmd}` exited {code}. Fix it before finishing "
                  f"(or explain why it can't be fixed). Last output:\n{out[-1500:]}")


def night_shift(root: Path) -> None:
    cfg_file = root / ".claude" / "night-shift.json"
    if not cfg_file.exists():
        return
    cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
    if not cfg.get("enabled"):
        return
    tasks = parse_todo(root)
    done = sum(t["status"] == "x" for t in tasks)
    ready = ready_tasks(tasks, until=cfg.get("until"))
    in_progress = [t["id"] for t in tasks if t["status"] == "~"]
    state_file = root / ".claude" / "night-shift.state.json"
    state = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    now = time.time()
    state.setdefault("last_done", -1)
    state.setdefault("idle", 0)
    state.setdefault("last_progress", now)
    if done > state["last_done"]:
        state.update(idle=0, last_progress=now)
    elif not in_progress:
        state["idle"] += 1  # only count idleness when nothing is running
    state["last_done"] = done
    state["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
    state_file.write_text(json.dumps(state), encoding="utf-8")

    if in_progress:
        # Background agents are working; Claude is just waiting for them. Let it wait, don't nag, don't count.
        return

    if not ready:
        blocked = [t["id"] for t in tasks if t["status"] == "!"]
        cfg["enabled"] = False
        cfg_file.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        notify("Night shift finished", f"{done} tasks done. Blocked: {', '.join(blocked) or 'none'}. See docs/NIGHT_REPORT.md")
        return
    if state["idle"] >= MAX_IDLE and now - state["last_progress"] >= MIN_IDLE_SECONDS:
        cfg["enabled"] = False
        cfg_file.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        notify("Night shift stalled", f"No progress after {MAX_IDLE} nudges. Next ready: {ready[0]['id']}. Needs a human.")
        return
    nxt = ", ".join(f"{t['id']} [{t['lane']}] {t['title']}" for t in ready[:2])
    block(f"NIGHT SHIFT is active ({len(ready)} ready tasks up to {cfg.get('until', 'the end')}). "
          f"Do not stop and do not ask the user questions. Next: {nxt}. Follow the /build workflow (~/.claude/skills/build/SKILL.md) for them; "
          "if a task cannot be completed, mark it [!] with a one-line reason in TODO.md and move on. "
          "Append a line per finished task to docs/NIGHT_REPORT.md.")


def main() -> None:
    data = read_input()
    root = project_dir(data)
    active = bool(data.get("stop_hook_active"))
    quality_gate(root, active)
    night_shift(root)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        print(f"stop_gate internal error (allowed to stop): {e}", file=sys.stderr)
    sys.exit(0)

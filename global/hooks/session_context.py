#!/usr/bin/env python3
"""SessionStart (startup|resume|clear|compact): inject a compact project status so a fresh/cleared/compacted
session knows where things stand without re-reading files. Plain stdout → added to Claude's context."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hf_common import parse_todo, project_dir, read_input, ready_tasks, run  # noqa: E402


def main() -> None:
    data = read_input()
    root = project_dir(data)
    code, _ = run(["git", "rev-parse", "--is-inside-work-tree"], cwd=root, timeout=5)
    if code != 0:
        return
    lines = ["[HackForge project status]"]
    _, branch = run(["git", "branch", "--show-current"], cwd=root, timeout=5)
    _, log = run(["git", "log", "--oneline", "-3"], cwd=root, timeout=5)
    _, dirty = run(["git", "status", "--porcelain"], cwd=root, timeout=5)
    _, tag = run(["git", "describe", "--tags", "--abbrev=0", "--match", "demo-safe-*"], cwd=root, timeout=5)
    lines.append(f"branch: {branch.strip() or '?'} | uncommitted files: {len([l for l in dirty.splitlines() if l.strip()])}"
                 f" | last demo-safe tag: {tag.strip() if tag and 'fatal' not in tag else 'none'}")
    if log.strip():
        lines.append("recent commits: " + " / ".join(l.strip() for l in log.strip().splitlines()))
    tasks = parse_todo(root)
    if tasks:
        counts = {s: sum(t["status"] == s for t in tasks) for s in "x~! "}
        lines.append(f"TODO.md: {counts['x']} done, {counts['~']} in progress, {counts['!']} blocked, {counts[' ']} todo")
        nxt = ready_tasks(tasks)[:3]
        if nxt:
            lines.append("next ready: " + "; ".join(f"{t['id']} [{t['lane']}] {t['title']}" for t in nxt))
        humans = [t for t in ready_tasks(tasks, include_human=True) if t["lane"] == "human"][:3]
        if humans:
            lines.append("waiting on humans: " + "; ".join(f"{t['id']} {t['title']}" for t in humans))
    ns = root / ".claude" / "night-shift.json"
    if ns.exists():
        try:
            cfg = json.loads(ns.read_text(encoding="utf-8"))
            if cfg.get("enabled"):
                lines.append(f"NIGHT SHIFT ACTIVE (until {cfg.get('until', 'end')}): work autonomously per /night-shift rules.")
        except Exception:
            pass
    print("\n".join(lines)[:1500])


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)

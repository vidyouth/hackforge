"""Shared helpers for HackForge hooks (stdlib only, cross-platform)."""
from __future__ import annotations

import json
import os
import platform
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

HOME_CFG = Path.home() / ".claude" / "hackforge.json"  # optional: {"ntfy_topic": "..."}


def read_input() -> dict:
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def project_dir(data: dict) -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd())


def run(cmd: list[str] | str, cwd: Path, timeout: int = 60, shell: bool = False) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, shell=shell,
                           encoding="utf-8", errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout}s"
    except Exception as e:  # missing binary etc.
        return 127, str(e)


# ---------- TODO.md parsing (format defined by /plan-tasks) ----------
TASK_RE = re.compile(r"^- \[(?P<st>[ x~!])\] (?P<id>T\d+) \[(?P<lane>[\w-]+)\] (?P<rest>.*)$")
DEPS_RE = re.compile(r"\|\s*deps:\s*(?P<deps>[^|]*?)\s*(?=\||$)")  # titles may contain '|', so search for the deps field
MILESTONE_RE = re.compile(r"^## (?P<m>M[\w]+)\b")


def parse_todo(root: Path) -> list[dict]:
    f = root / "TODO.md"
    if not f.exists():
        return []
    tasks, milestone = [], None
    for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
        if m := MILESTONE_RE.match(line.strip()):
            milestone = m.group("m")
            continue
        if t := TASK_RE.match(line.strip()):
            rest = t.group("rest")
            dm = None
            for dm in DEPS_RE.finditer(rest):  # last "| deps:" field wins
                pass
            deps_txt = dm.group("deps") if dm else ""
            title = (rest[: dm.start()] if dm else rest.split(" | ")[0]).strip()
            deps = [d for d in re.findall(r"T\d+", deps_txt)]
            tasks.append({"id": t.group("id"), "status": t.group("st"), "lane": t.group("lane"),
                          "title": title, "deps": deps, "milestone": milestone})
    return tasks


def ready_tasks(tasks: list[dict], until: str | None = None, include_human: bool = False) -> list[dict]:
    done = {t["id"] for t in tasks if t["status"] == "x"}
    order = []
    for t in tasks:
        if t["milestone"] and t["milestone"] not in order:
            order.append(t["milestone"])
    limit = order.index(until) if until in order else len(order) - 1
    allowed = set(order[: limit + 1]) if order else set()
    return [t for t in tasks
            if t["status"] == " " and all(d in done for d in t["deps"])
            and (not allowed or t["milestone"] in allowed)
            and (include_human or t["lane"] != "human")]


# ---------- notifications ----------
def notify(title: str, message: str) -> None:
    """Desktop toast + optional phone push (ntfy). Never raises."""
    message = message[:250]
    try:
        if os.environ.get("HACKFORGE_NO_TOAST"):
            raise RuntimeError("toasts disabled")
        system = platform.system()
        home = str(Path.home())  # never start the popup inside the project dir (Windows would lock it)
        if system == "Windows":
            ps = (
                "Add-Type -AssemblyName System.Windows.Forms;"
                "$n=New-Object System.Windows.Forms.NotifyIcon;"
                "$n.Icon=[System.Drawing.SystemIcons]::Information;$n.Visible=$true;"
                f"$n.ShowBalloonTip(8000,'{_ps(title)}','{_ps(message)}','Info');Start-Sleep -s 9;$n.Dispose()"
            )
            subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps], cwd=home,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        elif system == "Darwin":
            subprocess.Popen(["osascript", "-e", f'display notification "{message}" with title "{title}"'], cwd=home)
        else:
            subprocess.Popen(["notify-send", title, message], cwd=home)
    except Exception:
        pass
    try:
        topic = os.environ.get("HACKFORGE_NTFY_TOPIC")
        if not topic and HOME_CFG.exists():
            topic = json.loads(HOME_CFG.read_text(encoding="utf-8")).get("ntfy_topic")
        if topic:
            req = urllib.request.Request(f"https://ntfy.sh/{topic}", data=message.encode("utf-8"),
                                         headers={"Title": title})
            urllib.request.urlopen(req, timeout=5)
    except Exception:
        pass


def _ps(s: str) -> str:
    return s.replace("'", "''").replace("\n", " ")

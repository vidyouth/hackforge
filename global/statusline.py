#!/usr/bin/env python3
"""HackForge status line: model | context bar | 5h + 7d plan usage | cost | git branch.

Claude Code pipes session JSON on stdin and shows whatever we print. Runs locally, costs 0 tokens.
"""
import json
import subprocess
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
except Exception:
    pass

G, Y, R, C, D, X = "\033[32m", "\033[33m", "\033[31m", "\033[36m", "\033[2m", "\033[0m"


def color(pct: float) -> str:
    return R if pct >= 85 else Y if pct >= 60 else G


def until(epoch) -> str:
    if not epoch:
        return ""
    mins = max(0, int((epoch - time.time()) // 60))
    return f"{mins // 60}h{mins % 60:02d}m" if mins >= 60 else f"{mins}m"


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        print("[statusline: no data]")
        return

    model = (data.get("model") or {}).get("display_name", "?")
    ctx = int(((data.get("context_window") or {}).get("used_percentage")) or 0)
    bar = "█" * (ctx // 10) + "░" * (10 - ctx // 10)
    parts = [f"{C}[{model}]{X}", f"ctx {color(ctx)}{bar} {ctx}%{X}"]

    rl = data.get("rate_limits") or {}
    for key, label in (("five_hour", "5h"), ("seven_day", "7d")):
        win = rl.get(key) or {}
        pct = win.get("used_percentage")
        if pct is not None:
            reset = until(win.get("resets_at"))
            parts.append(f"{label} {color(pct)}{pct:.0f}%{X}{D}{' ↻' + reset if reset else ''}{X}")

    cost = ((data.get("cost") or {}).get("total_cost_usd")) or 0
    parts.append(f"{D}~${cost:.2f}{X}")

    try:
        branch = subprocess.check_output(
            ["git", "branch", "--show-current"], text=True, stderr=subprocess.DEVNULL, timeout=1
        ).strip()
        if branch:
            parts.append(f"{D}git:{X}{branch}")
    except Exception:
        pass

    print(" | ".join(parts))


if __name__ == "__main__":
    main()

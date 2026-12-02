#!/usr/bin/env python3
"""Notification hook: Windows toast (+ phone push via ntfy if configured) when Claude needs you
or a usage-limit auto-resume needs attention. Lets you do other work while Claude runs."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hf_common import notify, project_dir, read_input  # noqa: E402

LABELS = {
    "permission_prompt": "needs your approval",
    "idle_prompt": "is waiting for you",
    "quota_auto_resume_stale": "limit reset while PC slept: press Enter to resume",
    "quota_auto_resume_disabled": "stopped waiting for the usage limit",
    "quota_auto_resume_fired": "resumed after usage limit",
    "agent_needs_input": "background session needs input",
}

if __name__ == "__main__":
    try:
        data = read_input()
        kind = data.get("notification_type", "")
        project = project_dir(data).name
        notify(f"Claude ({project}) {LABELS.get(kind, '')}".strip(), data.get("message", "") or kind)
    except Exception:
        pass
    sys.exit(0)

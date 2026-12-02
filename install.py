#!/usr/bin/env python3
"""Install / update HackForge into your user-level Claude Code folder (~/.claude).

Safe to re-run: backs up existing files first, merges settings.json instead of overwriting.
Usage:  python install.py            (install)
        python install.py --dry-run  (show what would change)
"""
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "global"
DEST = Path.home() / ".claude"
DRY = "--dry-run" in sys.argv
COPY_DIRS = ["agents", "skills", "hooks", "commands", "output-styles"]  # filled in later sessions
COPY_FILES = ["CLAUDE.md", "statusline.py"]


def fwd(p: Path | str) -> str:
    """Forward-slash path (Git Bash eats backslashes)."""
    return str(p).replace("\\", "/")


def merge_lists(a: list, b: list) -> list:
    return a + [x for x in b if x not in a]


def merge_settings(existing: dict, ours: dict) -> dict:
    out = dict(existing)
    for key, val in ours.items():
        if key == "permissions" and isinstance(out.get(key), dict):
            perms = dict(out[key])
            for sub, v in val.items():
                perms[sub] = merge_lists(perms.get(sub, []), v) if isinstance(v, list) else v
            out[key] = perms
        elif key == "hooks" and isinstance(out.get(key), dict):
            hooks = dict(out[key])
            hooks.update(val)  # HackForge owns the events it defines
            out[key] = hooks
        else:
            out[key] = val
    return out


def main() -> None:
    print(f"HackForge install  ->  {DEST}{'  (dry run)' if DRY else ''}")
    backup = DEST / "backups" / f"hackforge-{time.strftime('%Y%m%d-%H%M%S')}"

    # 1. back up ONLY the exact files we will overwrite (never whole folders like skills/synced)
    planned = [Path(f) for f in COPY_FILES if (SRC / f).exists()] + [Path("settings.json")]
    for d in COPY_DIRS:
        if (SRC / d).is_dir():
            planned += [p.relative_to(SRC) for p in (SRC / d).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    to_backup = [rel for rel in planned if (DEST / rel).is_file()]
    if to_backup and not DRY:
        for rel in to_backup:
            (backup / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(DEST / rel, backup / rel)
    if to_backup:
        print(f"  backup: {len(to_backup)} file(s) -> {backup}")

    # 2. copy files and directories
    if not DRY:
        DEST.mkdir(parents=True, exist_ok=True)
    for f in COPY_FILES:
        if (SRC / f).exists():
            print(f"  copy   {f}")
            if not DRY:
                shutil.copy2(SRC / f, DEST / f)
    for d in COPY_DIRS:
        if (SRC / d).is_dir():
            print(f"  sync   {d}/")
            if not DRY:
                shutil.copytree(SRC / d, DEST / d, dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    # 3. merge settings.json
    ours = json.loads((SRC / "settings.template.json").read_text(encoding="utf-8"))
    py, claude_dir = fwd(sys.executable), fwd(DEST)

    def fill(obj):  # replace {{PYTHON}} / {{CLAUDE_DIR}} placeholders anywhere (quoted for spaces)
        if isinstance(obj, dict):
            return {k: fill(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [fill(v) for v in obj]
        if isinstance(obj, str):
            return (obj.replace("{{PYTHON_EXE}}", py)          # exec form (hooks with args): no quotes
                       .replace("{{PYTHON}}", f'"{py}"')         # shell form: quoted for spaces
                       .replace("{{CLAUDE_DIR}}", claude_dir))
        return obj

    ours = fill(ours)
    if "statusLine" in ours:  # quote the script path too, in case your username has spaces
        ours["statusLine"]["command"] = f'"{py}" "{claude_dir}/statusline.py"'
    settings_path = DEST / "settings.json"
    existing = json.loads(settings_path.read_text(encoding="utf-8")) if settings_path.exists() else {}
    merged = merge_settings(existing, ours)
    print(f"  merge  settings.json ({len(existing)} existing keys kept/merged)")
    if not DRY:
        settings_path.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")

    print("Done. Start a NEW Claude Code session to load everything.")


if __name__ == "__main__":
    main()

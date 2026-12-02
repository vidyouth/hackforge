#!/usr/bin/env python3
"""One-shot HackForge setup/update: validate → test hooks → install → MCP → git commit.
Safe to re-run. Usage:  python setup.py ["optional commit message"]
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
MCP_USER = {"context7": ["--transport", "http", "context7", "https://mcp.context7.com/mcp"]}


def step(title: str, cmd: list[str], must_pass: bool = True) -> bool:
    print(f"\n=== {title} ===")
    p = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, encoding="utf-8", errors="replace")
    out = (p.stdout + p.stderr).strip()
    lines = out.splitlines()
    fails = [l for l in lines if l.startswith("FAIL")]
    print("\n".join(fails + lines[-3:]) if lines else "(no output)")
    ok = p.returncode == 0
    print("OK" if ok else f"FAILED (exit {p.returncode})")
    if must_pass and not ok:
        sys.exit(f"\nStopped at: {title}. Send this output to Claude.")
    return ok


def main() -> None:
    step("1/5 Validate agents & skills", [PY, "tests/validate.py"])
    step("2/5 Hook behaviour tests", [PY, "tests/test_hooks.py"])
    step("3/5 Install into ~/.claude", [PY, "install.py"])

    print("\n=== 4/5 MCP servers (user scope) ===")
    claude = shutil.which("claude")
    if not claude:
        print("claude CLI not on PATH; skipping MCP setup")
    else:
        listed = subprocess.run([claude, "mcp", "list"], capture_output=True, text=True,
                                encoding="utf-8", errors="replace").stdout
        for name, args in MCP_USER.items():
            if name in listed:
                print(f"{name}: already configured")
            else:
                r = subprocess.run([claude, "mcp", "add", "--scope", "user", *args], capture_output=True, text=True)
                print(f"{name}: {'added' if r.returncode == 0 else 'FAILED: ' + (r.stderr or r.stdout).strip()}")

    print("\n=== 5/5 Git commit ===")
    if not (ROOT / ".git").exists():
        subprocess.run(["git", "init", "-q"], cwd=ROOT)
    subprocess.run(["git", "add", "-A"], cwd=ROOT)
    msg = sys.argv[1] if len(sys.argv) > 1 else "Update HackForge"
    r = subprocess.run(["git", "commit", "-q", "-m", msg], cwd=ROOT, capture_output=True, text=True)
    print("committed" if r.returncode == 0 else (r.stdout + r.stderr).strip() or "nothing to commit")

    print("\nAll done. Open a NEW Claude Code session (`claude`) to load the changes.")


if __name__ == "__main__":
    main()

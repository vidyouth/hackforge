#!/usr/bin/env python3
"""PreToolUse guard (Bash | Read | Edit | Write).

Blocks: destructive commands, force pushes, curl|sh, dumping env vars, reading/writing secret files,
hard-coded API keys in written code, and git commits whose staged diff contains secrets.
Asks: dangerous-but-sometimes-needed DB commands.
Exit 2 = block (stderr is shown to Claude). Fails OPEN on its own bugs; the permission deny-list is the hard layer.
"""
import json
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hf_common import project_dir, read_input, run  # noqa: E402

SECRET_PATTERNS = [
    (r"sk-ant-[A-Za-z0-9_\-]{20,}", "Anthropic API key"),
    (r"sk-(?:proj-)?[A-Za-z0-9_\-]{32,}", "OpenAI API key"),
    (r"AIza[0-9A-Za-z_\-]{35}", "Google API key"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"gh[pousr]_[A-Za-z0-9]{36,}", "GitHub token"),
    (r"sb_secret_[A-Za-z0-9_\-]{20,}", "Supabase secret key"),
    (r"eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}", "JWT (e.g. Supabase key)"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", "private key"),
]
SAFE_RM_TARGETS = {"node_modules", "dist", "build", ".venv", "venv", "__pycache__", ".pytest_cache",
                   ".ruff_cache", ".next", "coverage", ".turbo", "out", "tmp", ".mypy_cache"}


def block(msg: str) -> None:
    print(f"HackForge guard blocked this: {msg}", file=sys.stderr)
    sys.exit(2)


def ask(msg: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": "ask",
                                             "permissionDecisionReason": f"HackForge guard: {msg}"}}))
    sys.exit(0)


def is_secret_file(path: str) -> bool:
    name = Path(path.replace("\\", "/")).name.lower()
    if name.startswith(".env"):
        return not name.endswith((".example", ".sample", ".template"))
    return (name in {"id_rsa", "id_ed25519", "credentials.json"} or name.endswith((".pem", ".key", ".p12", ".pfx"))
            or name.startswith("service-account"))


def find_secret(text: str) -> str | None:
    for pat, label in SECRET_PATTERNS:
        if re.search(pat, text or ""):
            return label
    return None


def segments(cmd: str) -> list[list[str]]:
    out = []
    cmd = cmd.replace("\\", "/")  # Windows paths: shlex would eat backslashes as escapes
    for seg in re.split(r"&&|\|\||;|\||\n", cmd):
        try:
            toks = shlex.split(seg, posix=True)
        except ValueError:
            toks = seg.split()
        if toks and toks[0] == "sudo":
            toks = toks[1:]
        if toks:
            out.append(toks)
    return out


def check_bash(cmd: str, root: Path) -> None:
    low = cmd.lower()
    if re.search(r"(curl|wget|iwr|invoke-webrequest)[^|]*\|\s*(sh|bash|zsh|iex|invoke-expression|python)", low):
        block("piping a downloaded script into a shell")
    if re.search(r"remove-item\b.*-recurse.*-force|remove-item\b.*-force.*-recurse|\b(rd|rmdir)\s+/s\b|\bdel\s+/s\b|\bformat\s+[a-z]:", low):
        block("recursive force delete (PowerShell/cmd)")
    for toks in segments(cmd):
        exe = Path(toks[0]).name.lower()
        args = toks[1:]
        if exe == "rm":
            flags = "".join(a.lstrip("-") for a in args if a.startswith("-"))
            targets = [a for a in args if not a.startswith("-")]
            if ("r" in flags.lower()) and "f" in flags:
                if not targets or any(Path(t.rstrip("/\\")).name not in SAFE_RM_TARGETS for t in targets):
                    block("rm -rf outside build/cache folders. Delete specific files, or ask the user")
        if exe == "git" and args:
            sub = args[0]
            if sub == "push" and any(a in ("-f", "--force", "--force-with-lease") or a.startswith("--force") for a in args):
                block("force push")
            if sub == "reset" and "--hard" in args:
                block("git reset --hard discards work. Use git stash or a new branch")
            if sub == "clean" and any(a.startswith("-") and "f" in a for a in args):
                block("git clean -f deletes untracked files")
            if sub == "commit":
                code, diff = run(["git", "diff", "--cached", "-U0"], cwd=root, timeout=20)
                added = "\n".join(l for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
                if (label := find_secret(added)):
                    block(f"staged changes contain a {label}. Move it to .env and use an env var")
        if exe in ("printenv",) or (exe == "env" and not any("=" in a for a in args[:1])) or exe == "set" and not args:
            block("dumping environment variables can leak API keys")
        if exe in ("cat", "type", "less", "more", "head", "tail", "get-content", "gc", "bat", "grep", "rg", "findstr", "sed", "awk"):
            if any(is_secret_file(a) for a in args if not a.startswith("-")):
                block("reading a secrets file (.env / key). Use .env.example for variable names")
        if exe == "supabase" and args[:2] == ["db", "reset"]:
            ask("supabase db reset wipes the database")
    if re.search(r"\bdrop\s+(database|schema|table)\b|\btruncate\s+table\b", low):
        ask("destructive SQL (DROP/TRUNCATE)")


def main() -> None:
    data = read_input()
    tool, ti = data.get("tool_name", ""), data.get("tool_input") or {}
    root = project_dir(data)
    try:
        if tool == "Bash":
            check_bash(ti.get("command", ""), root)
        elif tool in ("Read", "Edit", "Write"):
            path = ti.get("file_path", "")
            if is_secret_file(path):
                block(f"{Path(path).name} is a secrets file. Use .env.example for variable names")
            content = ti.get("content", "") if tool == "Write" else ti.get("new_string", "")
            if tool != "Read" and (label := find_secret(content)):
                block(f"hard-coded {label} in {Path(path).name}. Read it from an environment variable")
    except SystemExit:
        raise
    except Exception as e:  # never break the session because of a guard bug
        print(f"guard internal error (allowed): {e}", file=sys.stderr)
    sys.exit(0)


if __name__ == "__main__":
    main()

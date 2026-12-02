#!/usr/bin/env python3
"""PostToolUse (Edit|Write): auto-format the touched file. Python → ruff (via uvx). TS/JS/CSS/JSON → project prettier.
Silent, never blocks. Saves Claude from spending tokens on formatting."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hf_common import project_dir, read_input, run  # noqa: E402

PRETTIER_EXT = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".css", ".scss", ".json", ".html"}


def find_up(start: Path, rel: str, stop: Path) -> Path | None:
    for d in [start, *start.parents]:
        if (d / rel).exists():
            return d / rel
        if d == stop or d == d.parent:
            break
    return None


def main() -> None:
    data = read_input()
    path = Path((data.get("tool_input") or {}).get("file_path", ""))
    if not path.is_file():
        return
    root = project_dir(data)
    ext = path.suffix.lower()
    if ext == ".py":
        uvx = shutil.which("uvx")
        if uvx:
            run([uvx, "ruff", "format", "--quiet", str(path)], cwd=path.parent, timeout=25)
    elif ext in PRETTIER_EXT and "node_modules" not in path.parts:
        prettier = find_up(path.parent, "node_modules/prettier/bin/prettier.cjs", root)
        node = shutil.which("node")
        if prettier and node:
            run([node, str(prettier), "--write", "--log-level", "silent", str(path)], cwd=prettier.parents[3], timeout=25)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)

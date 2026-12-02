#!/usr/bin/env python3
"""Validate HackForge agents and skills: frontmatter, names, models, cross-references.
Run: python tests/validate.py   (exit code 1 on any error)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "global"
MODELS = {"sonnet", "opus", "haiku", "fable", "inherit"}
COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
errors: list[str] = []


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.+)", text, re.S)
    if not m:
        errors.append(f"{path}: missing frontmatter or body")
        return {}
    data = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"')
    return data


skills = {}
for sk in sorted((ROOT / "skills").glob("*/SKILL.md")):
    fm = frontmatter(sk)
    name = fm.get("name", sk.parent.name)
    if name != sk.parent.name:
        errors.append(f"{sk}: name '{name}' != folder '{sk.parent.name}'")
    if not fm.get("description") or len(fm["description"]) > 1536:
        errors.append(f"{sk}: description missing or > 1536 chars")
    if fm.get("model") and fm["model"] not in MODELS:
        errors.append(f"{sk}: bad model {fm['model']}")
    for link in re.findall(r"\]\(([^)]+)\)", sk.read_text(encoding="utf-8")):
        if not link.startswith(("http", "#")) and not (sk.parent / link).exists():
            errors.append(f"{sk}: broken link {link}")
    skills[name] = fm

agents = {}
for ag in sorted((ROOT / "agents").glob("*.md")):
    fm = frontmatter(ag)
    for req in ("name", "description"):
        if not fm.get(req):
            errors.append(f"{ag}: missing {req}")
    if fm.get("model") and fm["model"] not in MODELS:
        errors.append(f"{ag}: bad model {fm['model']}")
    if fm.get("color") and fm["color"] not in COLORS:
        errors.append(f"{ag}: bad color {fm['color']}")
    for s in re.findall(r"[\w-]+", fm.get("skills", "")):
        if s not in skills:
            errors.append(f"{ag}: preloads unknown skill '{s}'")
    if fm.get("name") in agents:
        errors.append(f"{ag}: duplicate agent name {fm['name']}")
    agents[fm.get("name")] = fm

# every agent referenced by a pipeline skill must exist
for sk in (ROOT / "skills").glob("*/SKILL.md"):
    for ref in re.findall(r"\*\*([a-z-]+)\*\*", sk.read_text(encoding="utf-8")):
        if ref.endswith(("-engineer", "-tester", "-producer")) or ref in {"architect", "researcher", "reviewer"}:
            if ref not in agents:
                errors.append(f"{sk}: references missing agent '{ref}'")

RESERVED = {"plan", "review", "init", "help", "clear", "compact", "model", "status", "context", "memory", "agents", "config", "usage"}
for name in skills:
    if name in RESERVED:
        errors.append(f"skill '{name}' collides with a built-in command")

print(f"agents: {len(agents)} -> {', '.join(sorted(agents))}")
print(f"skills: {len(skills)} -> {', '.join(sorted(skills))}")
if errors:
    print("\nERRORS:\n  " + "\n  ".join(errors))
    sys.exit(1)
print("OK: all checks passed")

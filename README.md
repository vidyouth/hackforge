# HackForge: my reusable AI engineering workspace for Claude Code

Agents, skills, hooks, MCP config and rules that turn Claude Code into a gated build pipeline:
`/kickoff → /research → /architect → /plan-tasks → /build → /verify → /ship-demo → /retro`

## Install / update
```powershell
cd C:\projects\hackforge
python install.py --dry-run   # preview
python tests/validate.py      # check agents/skills are well-formed
python install.py             # backs up ~/.claude, then installs + merges settings
```
Then start a **new** Claude Code session.

## Layout
| Path | What |
|---|---|
| `global/` | Installed into `~/.claude/` (applies to every project) |
| `global/CLAUDE.md` | My standing instructions |
| `global/settings.template.json` | Model, permissions, status line (merged, never overwrites) |
| `global/statusline.py` | Model, context %, 5h/7d usage, cost, branch |
| `global/agents/` | 8 subagents: architect, backend/frontend/ai engineers, researcher, reviewer, qa-tester, demo-producer |
| `global/skills/` | Pipeline commands (/kickoff … /retro) + knowledge skills |
| `tests/validate.py` | Lints agent/skill frontmatter and cross-references |
| `docs/lessons/` | What each capability is + when to use it |

## Build log
- [x] Session 1: foundations (CLAUDE.md, settings, permissions, status line, installer)
- [x] Session 2: agents + pipeline skills
- [ ] Session 3: hooks + MCP + Night Shift runner
- [ ] Night: starter template built with the pipeline

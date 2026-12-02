# HackForge: my reusable AI engineering workspace for Claude Code

Agents, skills, hooks, MCP config and rules that turn Claude Code into a gated build pipeline:
`/kickoff → /research → /architect → /ui-design → /plan-tasks → /build → /verify → /ship-demo → /retro`

## Install / update
```powershell
cd C:\projects\hackforge
python install.py --dry-run   # preview
python setup.py "msg"         # validate + test + install + MCP + git commit (all-in-one)
python tests/validate.py      # check agents/skills are well-formed
python tests/test_hooks.py    # 44 hook behaviour tests
python install.py             # backs up ~/.claude, then installs + merges settings
```
Then start a **new** Claude Code session.

## One-time MCP setup
```powershell
claude mcp add --scope user --transport http context7 https://mcp.context7.com/mcp
```

## Layout
| Path | What |
|---|---|
| `global/` | Installed into `~/.claude/` (applies to every project) |
| `global/CLAUDE.md` | My standing instructions |
| `global/settings.template.json` | Model, permissions, status line (merged, never overwrites) |
| `global/statusline.py` | Model, context %, 5h/7d usage, cost, branch |
| `global/agents/` | 8 subagents: architect, backend/frontend/ai engineers, researcher, reviewer, qa-tester, demo-producer |
| `global/skills/` | Pipeline commands (/kickoff … /retro, /ui-design, /night-shift) + knowledge skills + vendored design skills (frontend-design by Anthropic, web-design-guidelines by Vercel; see each SOURCE.md) |
| `global/hooks/` | guard (safety), format, session_context, stop_gate (quality gate + night shift), notify |
| `global/skills/kickoff/templates/` | Per-project config: .mcp.json (Playwright, shadcn, Supabase), settings, quality gate |
| `tests/` | validate.py (agents/skills lint) + test_hooks.py (hook behaviour) |
| `docs/lessons/` | What each capability is + when to use it |

## Build log
- [x] Session 1: foundations (CLAUDE.md, settings, permissions, status line, installer)
- [x] Session 2: agents + pipeline skills
- [x] Session 3: hooks + MCP + /night-shift
- [ ] Night: starter template built with the pipeline

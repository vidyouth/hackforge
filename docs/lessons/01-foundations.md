# Lesson 1: Foundations (memory, settings, permissions, plan mode, context)

## 1. CLAUDE.md = Claude's standing memory
A markdown file Claude Code loads into **every** session automatically. It's how you stop repeating yourself.

| File | Scope | Use for |
|---|---|---|
| `~/.claude/CLAUDE.md` | You, every project | Your style and workflow rules (HackForge installs this) |
| `<project>/CLAUDE.md` | Everyone on the project (commit it) | Stack, commands, architecture, conventions |
| `<project>/CLAUDE.local.md` | You, this project only | Personal notes |
| `<project>/.claude/rules/*.md` | Scoped rules | e.g. frontend rules, backend rules |

**Rule of thumb:** every line is re-sent on every turn, so it costs usage every turn. Keep it short (<100 lines), specific ("run `uv run pytest`"), not vague ("write good code").
**Commands:** `/memory` (view/edit), `/init` (auto-generate a project CLAUDE.md from the code).

## 2. settings.json = behaviour switches
Same layering idea: `~/.claude/settings.json` (you) → `.claude/settings.json` (team, committed) → `.claude/settings.local.json` (you, this project). Higher = more specific wins; permission lists **merge**.
Holds: default `model`, `permissions`, `statusLine`, `hooks`, `env`. Check what loaded with `/status`.

## 3. Permissions = what Claude may do without asking
- `allow`: runs silently (safe, frequent: `git diff`, `uv run pytest`)
- `ask`: always confirms (dependency installs, `git push`)
- `deny`: never (reading `.env`, `rm -rf`, force push)
Syntax: `Tool(pattern)`, where `*` is a wildcard, e.g. `Bash(npm run *)`, `Read(**/.env)`. View with `/permissions`.
**Why it matters:** good allow-lists remove the constant "yes" clicking, which is what makes unattended/overnight runs possible. Deny-lists make it safe.

## 4. Permission modes: cycle with **Shift+Tab**
- **default**: asks for anything not allowed
- **acceptEdits**: auto-accepts file edits, still asks for risky commands
- **plan**: read-only; Claude researches and proposes a plan, changes nothing until you approve
`bypassPermissions` exists; we don't use it outside a sandbox.

## 5. Plan mode + `opusplan`: our most important habit
HackForge sets `"model": "opusplan"`: **Opus while in plan mode, Sonnet when executing.** You get the smart model for decisions and the efficient one for typing code.
Workflow: Shift+Tab into plan mode → describe the task → read the plan → correct it ("skip X, use Y") → approve → it builds.
A wrong plan caught in 30 seconds saves 30 minutes of wrong code and a chunk of your usage.

## 6. Context = Claude's working memory (the #1 skill)
Everything sits in one window: system prompt, CLAUDE.md, tool/MCP definitions, every file read, every command output, the chat.
As it fills: slower, costlier per turn, and **quality drops** (it forgets early details).
- `/context`: see what's using space
- `/clear`: wipe and start fresh (use between unrelated tasks; your CLAUDE.md reloads)
- `/compact [focus]`: summarize the conversation to free space while keeping the thread
- **Esc Esc**: rewind to an earlier message (and undo its code changes)
- `@path/to/file`: point Claude at exactly the file it needs instead of letting it search
Your status line shows `ctx %`: around 60%+, finish the current step, then `/clear` or `/compact`.

## 7. Usage on Pro
Two meters: **5h** rolling window + **7d** weekly. Your status line shows both live with reset timers. `/usage` gives detail.
Biggest savers: plan mode, `/clear` between tasks, Sonnet for building, short CLAUDE.md, few MCP servers.

## Try it (verification)
1. New Claude Code session in any project → status line visible at the bottom?
2. `/status` → "User settings" listed? `/memory` → shows HackForge global CLAUDE.md?
3. `/permissions` → see allow / ask / deny lists.
4. Shift+Tab until "plan mode" → ask "plan how you'd add a /health endpoint to a FastAPI app" → it plans, doesn't edit.
5. `/context` → see where tokens go.

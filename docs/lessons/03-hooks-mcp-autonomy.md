# Lesson 3: Hooks, MCP, and running Claude unattended

## Part A: Hooks = code that runs automatically at lifecycle events
CLAUDE.md is a *request* ("please run tests"). A hook is a *guarantee*: a script Claude Code itself runs at a fixed moment, every time, at **zero token cost** (unless it sends text back to Claude).

**Where:** `hooks` in settings.json → event → matcher (which tool) → command. HackForge uses exec form (`command` + `args`) so Windows paths never break.

| Event | Fires | HackForge hook | What it does |
|---|---|---|---|
| `PreToolUse` | before a tool runs; can **block** | `guard.py` (Bash/Read/Edit/Write) | blocks rm -rf, force push, `reset --hard`, curl\|sh, env dumps, reading `.env`, hard-coded API keys, commits containing secrets; *asks* on DROP TABLE / `supabase db reset` |
| `PostToolUse` | after a tool succeeds | `format.py` (Edit/Write) | ruff-formats Python, prettier-formats TS: Claude never wastes tokens on formatting |
| `SessionStart` | start / resume / `/clear` / compact | `session_context.py` | injects branch, last commits, TODO progress, next ready tasks, human tasks: a fresh session is oriented instantly |
| `Stop` | Claude is about to finish its turn | `stop_gate.py` | (A) **quality gate**: uncommitted changes + failing tests → "you're not done" (B) **night shift**: keeps going while tasks remain |
| `Notification` | Claude needs you / limit events | `notify.py` | Windows toast (+ phone push via ntfy) |

**Exit codes:** `0` = fine (stdout may be JSON with a decision) · `2` = **block**, stderr is shown to Claude as the reason · anything else = non-blocking error.
**Loop safety:** the Stop hook gets `stop_hook_active: true` when it already forced a continuation; the quality gate checks it so it nags once, not forever. Night shift gives up after 3 nudges with no newly finished task. Claude Code also caps consecutive Stop blocks.
**Security:** hooks run with *your* permissions. Never install hooks you haven't read, including from plugins/repos.
**Tests:** `python tests/test_hooks.py` runs 44 behaviour tests (blocked/allowed commands, secret scan, gate, night-shift logic).

## Part B: MCP = plug-in tools from outside
MCP (Model Context Protocol) servers give Claude new tools: read live docs, drive a browser, query your database.
- **Scopes:** `user` (all your projects, stored in `~/.claude.json`) · `project` (`.mcp.json` in the repo, shared with teammates, needs approval on first use) · `local` (you, this project).
- **Context cost:** tool definitions are loaded on demand (tool search), but each server still adds instructions. Fewer, focused servers = more room to think. Your baseline had ~12k tokens of claude.ai connectors (Drive, alphaXiv…). HackForge project settings turn those off in coding projects (`disableClaudeAiConnectors`).
- **Security:** an MCP server can feed text into Claude (prompt-injection risk) and act with your credentials. Scope narrowly: Supabase with `project_ref=` (one project only) and `features=` (only needed tool groups); writes (`apply_migration`, `execute_sql`) set to **ask**; never point it at real production data.

| Server | Scope | Why |
|---|---|---|
| **Context7** | user (all projects) | current, version-correct library docs → far fewer hallucinated APIs |
| **Playwright** | project | Claude opens your app, clicks, screenshots → frontend agent fixes its own UI; QA walks the demo flow |
| **shadcn** | project | browse/install real shadcn components instead of hand-rolling UI |
| **Supabase** | project | create tables/migrations, inspect schema, read logs, generate TS types |

Install Context7 once (PowerShell):
```powershell
claude mcp add --scope user --transport http context7 https://mcp.context7.com/mcp
```
The other three are written into each project's `.mcp.json` by `/kickoff` (template in `global/skills/kickoff/templates/mcp.json`). First use of Supabase: `/mcp` → supabase → Authenticate (browser login).
Commands: `claude mcp list` · `/mcp` (status, auth, enable/disable) · `/context` (cost).

## Part C: Running unattended (night shift)
Four built-in features + our hooks make this safe:
1. **Auto mode** (Shift+Tab): a classifier auto-approves low-risk actions, so the run doesn't stall on "allow?" prompts. Our deny-list + guard hook still block the dangerous stuff.
2. **Auto-continue at usage limit** (`/config` → "Continue automatically at usage limit"): when the 5-hour window runs out, Claude Code waits and resumes after reset. If the PC sleeps >30 min through the reset, it waits for Enter → **disable sleep while plugged in**.
3. **Stop hook night-shift mode**: Claude can't "decide it's done" while ready tasks remain; stalls are detected and end the run cleanly with a notification.
4. **Night branch + report**: all work on `night/<date>`, every task committed, `docs/NIGHT_REPORT.md` tells you what happened. Main is untouched; review with `git log` / `git diff main`.
Start: `/night-shift M1` → confirm the reminders → "go". Stop anytime: `/night-shift off`.

## Try it (verification)
1. `python tests/test_hooks.py` → 44/44.
2. In Claude Code: "run `cat .env`" → blocked by HackForge guard (and the deny rule).
3. "Create test.py with `x=1;y=2`" → file ends up formatted (`x = 1`) by the PostToolUse hook.
4. `/clear` → first reply should know branch + recent commits (SessionStart hook).
5. `claude mcp list` → context7 connected. Ask: "use context7: how do I create a FastAPI app with lifespan events?"

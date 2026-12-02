---
name: night-shift
description: Run the HackForge build loop autonomously (overnight / while away) up to a milestone, with preflight checks, safety rules, a night branch and a morning report. Use "/night-shift off" to stop.
argument-hint: "[until milestone, e.g. M2] | off"
disable-model-invocation: true
model: sonnet
---

# /night-shift: autonomous build with guard rails

Argument: $ARGUMENTS

## If the argument is `off`
Set `"enabled": false` in `.claude/night-shift.json`, append "Stopped manually <time>" to docs/NIGHT_REPORT.md, and stop.

## 1. Preflight (show a ✅/❌ list; if any ❌ that you can't fix yourself, STOP and tell me)
- [ ] Git repo, working tree clean (commit or stash first, ask me if unsure).
- [ ] docs/ARCHITECTURE.md contains `Status: APPROVED` and TODO.md exists with milestones.
- [ ] Target milestone = argument, or if empty the last milestone before `MZ`. It exists in TODO.md.
- [ ] `human` tasks that block tasks in scope are done (API keys in .env, Supabase project created). List any that aren't.
- [ ] `.claude/quality-gate.json` exists (create it from ~/.claude/skills/kickoff/templates/quality-gate.json if missing).
- [ ] Remind me to confirm (I must do these, you can't):
  1. Permission mode is **auto** (Shift+Tab until it says auto mode)
  2. `/config` → **Continue automatically at usage limit** = ON
  3. Laptop on charger, sleep disabled (`powercfg /change standby-timeout-ac 0`), Claude window left open
  4. Optional phone alerts: `~/.claude/hackforge.json` has `{"ntfy_topic": "<random-name>"}` and the ntfy app subscribes to it
Wait for me to reply "go" after the reminders.

## 2. Arm it
- `git checkout -b night/<YYYY-MM-DD-HHMM>`: all night work lands on this branch; main stays untouched.
- Write `.claude/night-shift.json`: `{"enabled": true, "until": "<milestone>", "started": "<iso time>", "branch": "<branch>"}`.
- Create `docs/NIGHT_REPORT.md` with a header (start time, target, branch) and a table: `time | task | result | commit | notes`.
- Commit `chore: start night shift`.

## 3. Night rules (follow until done; the Stop hook will keep you going)
- Work exactly like the build workflow in [../build/SKILL.md](../build/SKILL.md): dispatch lane agents (max 2 parallel), verify AC yourself, commit per task, update TODO.md.
- At the end of each milestone, follow [../verify/SKILL.md](../verify/SKILL.md); tag `demo-safe-<milestone>` only if it passes.
- **Never**: `git push`, add a dependency not named in docs/ARCHITECTURE.md or docs/DECISIONS.md, change docs/API.md, delete files outside build/cache folders, touch `.env`. If a task needs any of these, mark it `[!] needs-human: <reason>` and move on.
- If the same task fails twice, mark `[!]` with the error summary and move on. Don't loop.
- After each task, append a row to docs/NIGHT_REPORT.md.
- If context gets heavy (>60% on the status line), finish the current task and run /compact before the next.
- Don't ask me questions. I'm asleep. Make the conservative choice and note it in the report.

## 4. Finish
When no ready tasks remain in scope: write a `## Morning summary` in docs/NIGHT_REPORT.md: done / blocked (with reasons) / tags created / what I should do first / suggested next command. Set `"enabled": false`. Commit `chore: night shift report`.

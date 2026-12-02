---
name: build
description: Execute the next ready task(s) from TODO.md by dispatching lane agents (max 2 in parallel), verifying evidence, updating TODO.md and committing. Main loop of the HackForge pipeline.
argument-hint: "[task ids like T03 T04 | 'milestone M1' | empty = next ready]"
disable-model-invocation: true
---

# /build: TODO.md → working, committed code

Current state:
!`git status --short || true`
!`git log --oneline -5 || true`

## 1. Pick tasks
Read TODO.md. Scope = $ARGUMENTS, or if empty: the next ready tasks (all deps `[x]`, status `[ ]`) in the earliest unfinished milestone. Skip `human` lane tasks (list them for me instead).

## 2. Dispatch
- Lane → agent: backend → **backend-engineer**, frontend → **frontend-engineer**, ai → **ai-engineer**, qa → **qa-tester**, demo → **demo-producer**.
- If two ready tasks are in **different lanes and touch different folders**, run both agents **in parallel**. Never more than 2 at once.
- A trivial task (config tweak, < ~20 lines, one file) → do it yourself instead of spawning an agent.
- Give each agent: task id + title + AC verbatim, the relevant doc sections to read, and "report in your standard format".
- Mark dispatched tasks `[~]` in TODO.md.

## 3. Verify (never trust, always check)
For each returned task: run the AC command yourself (tests, lint, curl, tsc). Look at the actual result.
- Pass → mark `[x]`, commit `T03: <title>` (only that task's files).
- Fail → send back to the same agent ONCE with the exact failure output. Still failing → mark `[!]` with a one-line reason and move on.
- `CONTRACT ISSUE:` from an agent → stop and show me; contract changes need my OK and go into docs/API.md first.

## 4. Loop or stop
- If $ARGUMENTS was `milestone Mx`, continue until the milestone is done or blocked.
- When a milestone completes, tell me and suggest `/verify`.
- Watch context: if it's getting heavy, finish the current task, then recommend `/compact` before continuing.

## Report (max 12 lines)
Tasks done/blocked · evidence (test counts) · commits made · human tasks waiting on me · next ready tasks.

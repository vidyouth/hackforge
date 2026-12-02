---
name: plan-tasks
description: Turn the approved architecture into TODO.md with milestones, lanes, dependencies and testable acceptance criteria, ready for agents and teammates. Fourth step of the HackForge pipeline.
argument-hint: "[optional: team members and their strengths, hours left]"
disable-model-invocation: true
model: opus
effort: high
---

# /plan-tasks: architecture → TODO.md

Precondition: docs/ARCHITECTURE.md says `Status: APPROVED`, and if there is a frontend, docs/DESIGN.md says `Status: APPROVED`. If not, stop and name the missing step.
Context from me: $ARGUMENTS

## Write `TODO.md` in exactly this format
```
# TODO: <project>
Legend: [ ] todo · [~] in progress · [x] done · [!] blocked
Lanes: backend · frontend · ai · qa · demo · human (teammates / me)

## M0: Scaffold + vertical slice (target: demo-safe-M0)
- [ ] T01 [backend] <title> | deps: - | AC: <testable criteria; command that proves it>
- [ ] T02 [frontend] <title> | deps: - | AC: ...
...
## M1: <layer L1 name>
...
```

## Rules
- M0 = repo scaffold, env setup, health check, design tokens + app shell per docs/DESIGN.md, ONE core flow end-to-end with real AI call and seed data. Nothing fancy.
- Then one milestone per architecture layer (L1, L2, L3). Each milestone ends demo-able.
- Tasks are 20-60 min of agent work, touch one lane, and have AC that a command or screenshot can prove.
- Mark tasks that can run in parallel by having no deps between them (backend and frontend both build against docs/API.md).
- Add `human` tasks for things only people can do: API keys, Supabase project creation, organizer questions, recording the backup video, slides, rehearsing the pitch. Assign teammates if named.
- Last milestone: `MZ: Demo hardening` (seed data, demo mode/fallbacks, README, pitch, backup video, final /verify).
- Total plan must fit the hours left with ~25% buffer. If it doesn't, cut from the last layers, never from M0 or MZ.

## Then
Show me: milestone list with task counts, the critical path, which tasks can go in parallel, and the human tasks. **Stop for approval.** On approval commit `docs: plan approved`. Next step: `/build`.

---
name: kickoff
description: Start a hackathon/project from a problem statement. Sets up repo docs, analyzes the problem and judging criteria, proposes ranked solution angles. First step of the HackForge pipeline.
argument-hint: "[path to problem statement file, or paste the text]"
disable-model-invocation: true
model: opus
effort: high
---

# /kickoff: problem → PROBLEM.md + ranked angles

Input: $ARGUMENTS (a file path or pasted problem statement). If empty, ask me for it and stop.

## 1. Set up the project (skip parts that already exist)
- `git init` if not a repo. Create `docs/`, `backend/`, `frontend/` folders (empty is fine).
- Create the project `CLAUDE.md` from [templates/PROJECT_CLAUDE.md](templates/PROJECT_CLAUDE.md), filling the problem one-liner.
- Copy the raw problem statement into `docs/PROBLEM_STATEMENT_RAW.md` verbatim.
- Copy project config from [templates/](templates/) (don't overwrite existing files):
  - `templates/claude-settings.json` → `.claude/settings.json` (project permissions, claude.ai connectors off to save context)
  - `templates/quality-gate.json` → `.claude/quality-gate.json` (Stop-hook test gate; skips parts that don't exist yet)
  - `templates/mcp.json` → `.mcp.json` (Playwright, shadcn, Supabase). Ask me for the Supabase project ref (Project Settings → General → Project ID) and replace `__SUPABASE_PROJECT_REF__`; if I don't have it yet, add a `human` task.
- `.gitignore` must include `.env`, `.env.*`, `!.env.example`, `node_modules/`, `.venv/`, `.claude/settings.local.json`, `.claude/night-shift.state.json`.

## 2. Analyze → write `docs/PROBLEM.md`
1. **Restated problem** in 3 sentences: who hurts, how much (find or estimate a number), why now.
2. **Explicit requirements** (quote-level faithful) vs **implicit expectations** (what engineers judging at Bosch will assume: working demo, sound architecture, scalability, security).
3. **Judging criteria**: list given ones; if none given, infer them using the hackathon-judging skill and say they're inferred.
4. **Constraints**: time, data availability, APIs, compute, team size.
5. **Ambiguities**: questions to ask organizers TODAY (max 5, most decision-changing first).
6. **Domain hooks**: where this touches Bosch's business (mobility/automotive, manufacturing/Industry 4.0, IoT/smart home, energy). Use the researcher agent only if the domain is unfamiliar (one call).
7. **Three solution angles**, a table scoring each 1-5 on: judge impact, AI depth, feasibility in ~2 days, demo wow, Bosch fit. One-paragraph description each, plus the "wow moment" of its demo.

## 3. Stop and ask
Show me a 10-line summary + the angles table. Ask me to pick an angle (or merge two) and answer the ambiguity questions I can. **Do not start research or architecture until I choose.**
After I choose, append `## Chosen angle` to docs/PROBLEM.md and tell me the next step: `/research` (if unknowns) or `/architect`.

---
name: research
description: Resolve the open technical and domain questions for the chosen angle using researcher subagents; writes docs/RESEARCH.md. Second step of the HackForge pipeline.
argument-hint: "[optional: specific questions]"
disable-model-invocation: true
---

# /research: unknowns → docs/RESEARCH.md

1. Read docs/PROBLEM.md (chosen angle + ambiguities). Combine with $ARGUMENTS into a list of research questions.
2. Keep only questions whose answer changes a design decision (max 6). Group them into at most **2 independent batches** (e.g. "AI approach & models" vs "data sources & APIs").
3. Launch one **researcher** subagent per batch, **in parallel**, each told to append its section to `docs/RESEARCH.md` and return the short brief.
4. Read only the briefs (not the raw pages). Add a final `## Decisions this implies` section to docs/RESEARCH.md (bullets).
5. Report: 8-line summary + anything that changes the chosen angle. Next step: `/architect`.

Do not research things that are already decided or that you already know reliably (e.g. how FastAPI routing works).

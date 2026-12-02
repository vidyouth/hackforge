---
name: retro
description: Short retrospective after a build session or mock hackathon; turns lessons into concrete improvements to CLAUDE.md, agents and skills.
disable-model-invocation: true
---

# /retro: get better every run

1. Gather evidence: `git log --oneline` for the session, TODO.md (blocked/failed tasks), docs/REVIEW.md, and what I tell you: $ARGUMENTS
2. Write `docs/RETRO.md` (dated section):
   - What went well (keep)
   - What wasted time or usage (with the specific cause: vague AC, agent re-reading too much, missing contract, flaky tool...)
   - Top 3 changes, each mapped to a concrete file edit: project CLAUDE.md rule, a HackForge agent/skill tweak in `C:/projects/hackforge/global/...`, or a new hook.
3. Apply project-level changes (project CLAUDE.md) directly. For HackForge changes, show me the exact diff and wait for approval, because they affect every future project.

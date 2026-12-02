---
name: architect
description: Produce or revise the system design (ARCHITECTURE, API contract, DATA, DECISIONS) via the architect subagent, then stop for human approval. Third step of the HackForge pipeline.
argument-hint: "[optional: revision instructions]"
disable-model-invocation: true
---

# /architect: design + human checkpoint

1. Check docs/PROBLEM.md has a `## Chosen angle`. If not, stop and tell me to finish /kickoff.
2. Delegate to the **architect** subagent. Pass: the chosen angle, team size if known, and these revision instructions if any: $ARGUMENTS
3. When it returns, sanity-check (don't rewrite): does docs/API.md cover every arrow in the sequence diagram? Is L0 truly buildable in ~6 hours? Does every component have an owner lane? Fix small gaps yourself; send big ones back to the architect once.
4. Present to me:
   - the component diagram (render the Mermaid as text) and the L0-L3 layer plan,
   - top 3 risks and the open questions,
   - "Approve, or tell me what to change."
5. **STOP. Do not run /plan-tasks or write code until I explicitly approve.** On approval, add `Status: APPROVED <date>` at the top of docs/ARCHITECTURE.md and commit `docs: architecture approved`. Next step: `/ui-design` if there is a frontend (tell me to drop Stitch exports / reference screenshots into `frontend/design/` first), otherwise `/plan-tasks`.

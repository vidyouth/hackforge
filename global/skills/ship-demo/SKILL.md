---
name: ship-demo
description: Prepare the demo and pitch: seed data, README, diagrams, 3-minute demo script, pitch, slide outline, demo-mode fallbacks, final checklist. Use in the last hours or after a demo-safe milestone.
disable-model-invocation: true
---

# /ship-demo: make it win in 3 minutes

1. Delegate to **demo-producer** with: docs/PROBLEM.md (chosen angle + judging criteria), docs/ARCHITECTURE.md, latest docs/REVIEW.md, and eval results if any.
2. In parallel (separate lane), if the demo-mode fallback is missing, dispatch **ai-engineer** to add it (cached AI responses + `DEMO_MODE=true` switch).
3. Run the final checklist yourself and show it to me with ✅/❌:
   - [ ] Fresh clone runs with the README commands (≤5)
   - [ ] Seed data loads in one command; dashboards look alive
   - [ ] Core flow works with wifi OFF in demo mode
   - [ ] Every screen has loading/empty/error states; no console errors
   - [ ] Latest `demo-safe-*` tag points at what we'll demo
   - [ ] docs/DEMO_SCRIPT.md rehearsed under 3:00 (human)
   - [ ] Backup screen recording of the full demo saved (human)
   - [ ] Architecture diagram + eval numbers ready for slides
   - [ ] 5 judge Q&A answers prepared, every teammate can explain their part
4. List the human tasks remaining, with owner if known.

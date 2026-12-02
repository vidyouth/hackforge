---
name: verify
description: Milestone quality gate. QA tests then independent Opus review, fix critical issues, and tag demo-safe when green. Use after each milestone and before demos.
argument-hint: "[optional: milestone id or scope]"
disable-model-invocation: true
---

# /verify: milestone gate

Scope: $ARGUMENTS (default: everything since the last `demo-safe-*` tag).

1. Run **qa-tester** on the scope (tests + core demo flow walkthrough). Wait for its report.
2. Run **reviewer** on the same scope (it runs after QA so it can see the new tests). Wait for its report.
3. Write `docs/REVIEW.md` (append a dated section): QA results, reviewer verdict, findings table with status.
4. Fix every CRITICAL and HIGH finding by dispatching the right lane agent (max 2 in parallel), then re-run the failing tests. MEDIUM → add to TODO.md as tasks in the next milestone.
5. If all tests pass and no CRITICAL/HIGH remain: `git tag demo-safe-<milestone>` and say so. If not, list exactly what blocks the tag.

Report (max 12 lines): verdict, tag created or blockers, counts of findings fixed/deferred.

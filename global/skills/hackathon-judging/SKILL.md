---
name: hackathon-judging
description: What wins corporate/engineering AI hackathons: inferred judging criteria, demo and pitch rules, common failure modes. Use when choosing an angle, scoping, or preparing the demo/pitch.
---

# How engineering judges score (use when criteria aren't given)

| Criterion | Typical weight | What they actually look for |
|---|---|---|
| Problem fit & impact | 25% | Solves THEIR stated problem; a real number for the pain; clear user |
| Technical depth & architecture | 25% | Sound, explainable design; real AI (agents/RAG/evals), not a prompt wrapper |
| Working demo | 25% | End-to-end flow works live, fast, no crashes |
| Innovation | 15% | One non-obvious idea the others won't have |
| Presentation | 10% | Clear story, every teammate can answer questions |

## Winning patterns
- **Depth over breadth**: one core flow done brilliantly beats five half-features.
- **Show the AI thinking**: visible agent steps, citations, confidence, evals with numbers.
- **Production signals** (cheap, high value): tests, CI badge, Docker, tracing, error handling, `.env.example`, clean README.
- **Domain realism**: realistic seed data in the company's domain (automotive diagnostics, manufacturing sensors, IoT telemetry, supply chain).
- **Scalability story**: one slide on how it scales (queues, caching, multi-tenant, cost per request).
- **Bosch fit**: name the business unit/use case it would serve and who would use it Monday morning.

## Demo rules
- 3 minutes: 20s problem → 2min live flow with one wow moment at ~1:30 → 40s architecture + results.
- Pre-filled inputs, seeded data, demo mode on, browser zoom set, notifications off, backup video ready.
- Never demo a feature that isn't demo-safe tagged. Never live-code.

## Failure modes to avoid
Buzzword stacking (blockchain/AR for no reason) · auth/onboarding eating hours · ugly default UI · demo depends on venue wifi · nobody can explain the architecture · over-claiming ("production-ready") · features finished but not integrated.

## What to drop under time pressure
Analytics tracking, complex auth (use a demo user), settings pages, multi-language, perfect mobile layout beyond "doesn't break".

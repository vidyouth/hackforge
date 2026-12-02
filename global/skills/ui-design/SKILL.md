---
name: ui-design
description: Set the visual direction and design system (docs/DESIGN.md, tokens, a static HTML preview) from the approved architecture and any Stitch/reference exports in frontend/design/, then stop for human approval. Runs after /architect, before /plan-tasks.
argument-hint: "[optional: style notes, e.g. 'like Stitch variant 2 but calmer']"
disable-model-invocation: true
model: opus
effort: high
---

# /ui-design: look and feel, approved before any frontend code

Precondition: docs/ARCHITECTURE.md says `Status: APPROVED` and the project has a frontend. Notes from me: $ARGUMENTS

## 1. Gather the brief
- docs/PROBLEM.md: users, core demo flow, judging criteria. docs/ARCHITECTURE.md: screens and what each shows.
- `frontend/design/`: reference material I dropped in: Stitch exports (PNG screenshots, HTML/code, its DESIGN.md), screenshots of apps I like. **Look at every image.** If the folder is empty or missing, say so and design from the brief.

## 2. Design (follow the frontend-design skill's process)
- Ground the direction in the subject's real world (its instruments, materials, vocabulary), not generic SaaS.
- Dashboards are *operate* surfaces: scanability, hierarchy and precision first; spend boldness on **one** memorable element (e.g. the live agent-reasoning timeline, or a signature gauge).
- Draft the token plan, then check it against the generic-AI defaults listed in frontend-design; revise anything that reads as default and say what you changed.

## 3. Write `docs/DESIGN.md`
1. **Direction**: 3-4 sentences + the one memorable element.
2. **Tokens**: colors as named hex (base, surface, text, muted, border, accent, success/warn/danger/info) + a 5-6 color chart palette with contrast checked; typography (families available via Google Fonts/Fontsource, type scale, weights, tabular numerals for data); spacing scale; radius by hierarchy; elevation; motion (durations, easing, the single orchestrated moment, reduced-motion behavior); icon set (lucide).
3. **Screens**: for each screen an ASCII wireframe, the shadcn/ui components used, and its loading / empty / error states.
4. **Component rules**: KPI card, chart, table, live event feed, chat + agent step timeline, citations, confidence indicator, toasts.
5. **From the references**: what we keep, what we change, and why.

## 4. Build a preview: `frontend/design/preview.html`
One self-contained static HTML file (inline CSS, fonts via Google Fonts link, no build step) showing the **main dashboard + copilot panel** with realistic domain content and the exact tokens. If Playwright MCP is available, screenshot it at 1440px and 390px, critique against DESIGN.md and the web-design-guidelines skill, fix once.

## 5. Checkpoint: STOP
Show me: the direction in 2 lines, the palette and fonts, and tell me to open `frontend/design/preview.html` in my browser. Ask: approve, or adjust (e.g. "bolder", "calmer", "more like reference X", "different accent").
**Do not write app code.** On approval: add `Status: APPROVED <date>` to the top of docs/DESIGN.md, commit `docs: design approved`, and say the next step is `/plan-tasks`.

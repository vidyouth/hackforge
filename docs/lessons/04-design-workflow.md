# Lesson 4: Getting a pretty frontend (and vetting skills from the internet)

## Why AI frontends usually look bad
Not because the model can't write CSS, but because nobody **decided the look** first. Without a direction, every model falls back to the same defaults (purple gradients, identical rounded cards, Inter font, all-caps labels). Fix = design first, approve it, then build to it.

## The HackForge design flow
```
Google Stitch (free, you)  ──►  frontend/design/   (PNG screenshots + exported HTML/DESIGN.md)
                                      │
/ui-design (Opus + frontend-design skill)
   → docs/DESIGN.md  (direction, tokens, wireframes, component rules)
   → frontend/design/preview.html  (open in your browser)
                                      │
                          YOU APPROVE THE LOOK
                                      │
/plan-tasks → /build → frontend-engineer (preloads react-ui-system + frontend-design + web-design-guidelines)
   implements tokens once → builds screens to DESIGN.md → Playwright screenshot → compare with preview → fix
```

## Tools and when to use them
| Tool | Use it for | Why / why not |
|---|---|---|
| **Google Stitch** | exploring 2-3 visual directions fast, exporting a reference | free, React/HTML export, MCP export exists |
| **Claude Code + skills** | building the real app to the approved design | keeps one codebase, our pipeline, tests, contract |
| Lovable / Bolt | throwaway inspiration only | builds its own app + Supabase wiring; fights our pipeline; credit limits |
| Figma | only if a designer already works there | extra step with no designer |
| shadcn MCP / blocks | real components, e.g. `npx shadcn@latest add dashboard-01 sidebar-07` | polished, accessible building blocks |

**Stitch prompt tips:** name the domain and the user ("plant engineer"), the screen's job, the key widgets, a mood ("calm industrial control room, dark, precise"), and ask for 3 variants. Export the favourite: screenshot (PNG) + code into `frontend/design/`.

## Vetting skills/plugins from GitHub: the checklist we used
1. **Source:** official org (anthropics, vercel-labs) or a maintainer with a track record? Recent commits?
2. **Read every file** before installing: SKILL.md, references, scripts.
3. **Red flags:** scripts that download/run binaries, network fetches at runtime, hooks on every edit/stop, instructions to read secrets or send data anywhere, "ignore previous instructions".
4. **Overlap/cost:** does it duplicate something we have? Does it add hooks/context to every session?
5. **Pin it:** vendor a copy with the commit hash (SOURCE.md) so it can't change under you.

Results today:
- ✅ `frontend-design` (Anthropic): pure instructions; teaches direction, typography, avoiding generic AI looks.
- ✅ `web-design-guidelines` (Vercel): pure instructions + a bundled rules file whose SHA-256 matched the pinned hash; 100+ UI/accessibility rules for review.
- ❌ `impeccable`: excellent ideas, but its launcher downloads and runs a binary, and its plugin adds hooks on every Edit/Write and a 30s Stop pass. Unreviewed code execution + collides with our hooks. Popular ≠ right for us.

## Try it
1. In Claude Code: "What does the frontend-design skill say about generic AI aesthetics? 3 bullets." (checks it's installed)
2. After `/ui-design`, open `frontend/design/preview.html` and judge: does it look like a *manufacturing control room* or a *generic SaaS template*? Say "bolder"/"calmer"/"more like variant 2" until you love it.

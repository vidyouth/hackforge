---
name: react-ui-system
description: Design system and conventions for polished React + TypeScript (Vite) frontends with Tailwind, shadcn/ui, TanStack Query, charts and motion. Use when building or reviewing any UI.
---

# React UI system: polished by default

Verify exact library APIs with Context7 / shadcn MCP when available.

## Design tokens first: they come from the approved docs/DESIGN.md (made by /ui-design). Implement them once as CSS variables + Tailwind theme; never hard-code colors/sizes in components. Defaults below apply only if DESIGN.md is silent.
- **One** accent color + neutrals; semantic colors for success/warn/danger. Dark mode by default for dashboards.
- Type scale: 12/14/16/20/24/32/48. Body 14-16. Max 2 font weights per screen region.
- Spacing on a 4px grid (Tailwind default). Generous whitespace: cards `p-6`, sections `gap-6`/`gap-8`.
- Radius consistent (e.g. `rounded-xl` cards, `rounded-lg` inputs). Subtle borders over heavy shadows.

## Layout patterns that look professional
- App shell: left sidebar nav + top bar + content max-width container.
- Dashboards: KPI stat cards row → primary chart → table/list. Numbers big, labels small and muted.
- AI features: chat/stream panel with visible agent "steps" (thinking → tool call → result) as a timeline. Judges love seeing the agent work.
- Empty states with an icon, one sentence, one primary action. Skeleton loaders that match final layout. Errors inline with retry.

## Stack conventions
- Components: shadcn/ui (copy-in components) + lucide-react icons. Don't hand-roll buttons/dialogs/tables.
- Data: TanStack Query for server state (`useQuery`/`useMutation`, query keys per resource); a typed `api.ts` client whose types mirror docs/API.md. Local UI state with useState; no global store unless truly needed.
- Streaming: `fetch` + ReadableStream (or EventSource) for SSE, render tokens incrementally.
- Charts: Recharts (simple) with tokens-based colors; always label axes/units.
- Motion: subtle and purposeful (fade/slide 150-250ms on mount, layout transitions on list changes) via the project's motion library. No bouncing, no spinning logos.
- Realtime: Supabase Realtime subscription in a hook (`useRealtimeX`) that invalidates the matching query.
- Forms: react-hook-form + zod; inline validation messages.
- Accessibility basics: semantic elements, labels on inputs, focus rings visible, contrast ≥ 4.5:1.

## Self-review checklist (do it with screenshots)
Alignment on a grid? One clear primary action per screen? Consistent spacing? Text hierarchy readable at a glance? Looks good at 1440px and 390px? No layout shift when data loads?

## Commands
`npm create vite@latest frontend -- --template react-ts` · `npx shadcn@latest init` · `npx shadcn@latest add button card ...` · `npm run dev` · `npm run lint` · `npx tsc --noEmit`

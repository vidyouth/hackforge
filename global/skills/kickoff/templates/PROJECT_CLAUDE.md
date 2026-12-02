# <Project name>
<One-line problem + solution>

## Stack
- backend/: Python 3.13, FastAPI, Pydantic v2, uv, pytest, ruff. Run: `cd backend && uv run fastapi dev app/main.py`
- frontend/: React + TypeScript (Vite), Tailwind, shadcn/ui, TanStack Query. Run: `cd frontend && npm run dev`
- Data: Supabase (Postgres + pgvector + auth + realtime). Migrations in `supabase/migrations/`.
- AI: provider-agnostic client in `backend/app/ai/` (Gemini dev / Claude or OpenAI demo).

## Commands
- Backend tests: `cd backend && uv run pytest -q` · lint: `uv run ruff check --fix .`
- Frontend checks: `cd frontend && npm run lint && npx tsc --noEmit`
- Seed demo data: `<fill in>`

## Source of truth
- docs/PROBLEM.md (what & why) → docs/ARCHITECTURE.md, docs/API.md, docs/DATA.md (how) → TODO.md (tasks, status)
- API contract changes go through docs/API.md first, then both sides.

## Pipeline
/kickoff → /research → /architect (human approves) → /ui-design (human approves the look) → /plan-tasks (human approves) → /build → /verify → /ship-demo → /retro
Git tags `demo-safe-*` mark versions that demo correctly. Never break the latest demo-safe path.

## Project rules
<added during the build: gotchas, conventions, decisions>

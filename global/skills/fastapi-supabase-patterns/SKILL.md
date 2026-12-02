---
name: fastapi-supabase-patterns
description: Conventions for FastAPI + Supabase backends (project layout, Pydantic models, async routes, Supabase/pgvector access, SSE streaming, errors, tests). Use when writing or reviewing backend Python code.
---

# FastAPI + Supabase patterns

Verify exact library APIs with Context7 / official docs when unsure. Versions move fast.

## Layout (`backend/`)
```
app/
  main.py            # create_app(): CORS, routers, exception handlers, /health
  config.py          # pydantic-settings Settings, reads env vars, cached get_settings()
  deps.py            # FastAPI dependencies: get_settings, get_supabase, get_current_user
  routers/<feature>.py   # thin: validate → call service → return model
  services/<feature>.py  # business logic, no FastAPI imports
  repos/<feature>.py     # all Supabase/DB calls live here
  models/<feature>.py    # Pydantic request/response models (match docs/API.md names)
  ai/                    # owned by ai-engineer
tests/                   # pytest, httpx AsyncClient / TestClient, fixtures in conftest.py
pyproject.toml           # managed by uv
```

## Rules
- Async routes; `response_model` on every route; status codes explicit (201 create, 404, 422).
- Errors: raise domain exceptions in services, map them to HTTPException in one handler. Error body `{"error": {"code": str, "message": str}}`.
- Settings via env only (`SUPABASE_URL`, `SUPABASE_KEY`, `LLM_PROVIDER`, ...). Keep `.env.example` complete.
- CORS: explicit frontend origins (`http://localhost:5173` + deployed URL), never `*` with credentials.
- Supabase: use the service-role key **only** in the backend; enable RLS on user data tables; the frontend uses the anon key.
- pgvector: `vector(<dims>)` column matching the embedding model; similarity search via a SQL function (`match_documents(query_embedding, match_count, filter)`) called with `rpc`. Add an HNSW or IVFFlat index once rows > ~1k.
- Long AI responses: stream with Server-Sent Events (`StreamingResponse`, `media_type="text/event-stream"`), events `token`, `step`, `done`, `error`.
- Background or slow work: return a job id immediately, push progress via Supabase Realtime or SSE.
- Logging: structured (`logger.info("event", extra={...})`), never log secrets or full prompts with user PII.

## Tests
- `TestClient(create_app())` with dependency overrides for Supabase and LLM clients (fakes, not network).
- One happy path + one failure path per endpoint minimum. `uv run pytest -q` must be green before commit.

## Commands
`uv init` · `uv add fastapi[standard] pydantic-settings supabase httpx` · `uv add --dev pytest pytest-asyncio ruff` · `uv run fastapi dev app/main.py` · `uv run pytest -q` · `uv run ruff check --fix .`

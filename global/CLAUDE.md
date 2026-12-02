# Global instructions (HackForge)

## Me
- CS student, Windows laptop. Main stack: Python 3.13 + FastAPI, React + TypeScript (Vite), Supabase (Postgres/pgvector/auth/realtime).
- I'm learning to drive Claude Code well. Briefly explain *why* behind key design decisions (1-2 lines), not basics.

## How we work
- Multi-file or unclear task -> plan first (plan mode), wait for my approval, then build.
- Build in small vertical steps. After each step: run the relevant tests/linters, then `git commit` with a clear message.
- Never say "done" without showing evidence (test output, command result, or screenshot).
- Ask before: adding a new dependency or framework, changing architecture, deleting files, pushing to git, anything touching secrets.
- If stuck after 2 attempts on the same error: stop, summarize what you tried, propose options.
- Prefer boring, well-known libraries over clever ones. No placeholder/mock code unless I ask; mark any stub with `TODO(stub)`.

## Code standards
- Python: type hints, Pydantic models, async FastAPI routes, `uv` for deps, `ruff` + `pytest`.
- TypeScript: strict mode, functional components, Tailwind + shadcn/ui, no `any`.
- Secrets only via environment variables; never read or print `.env` files. Keep `.env.example` up to date.
- Every user-facing feature needs loading, empty and error states.

## Context and usage discipline
- Use subagents for broad codebase searches or long log/test output; return summaries, not dumps.
- Don't re-read files you already have in context. Read only the line ranges you need in big files.
- Keep replies concise: what changed, evidence, next step.
- Project facts and decisions live in the project's CLAUDE.md and docs/, not in chat.

## Windows notes
- Shell commands run in Git Bash: use forward slashes in paths. Use `python` / `uv run` for scripts.

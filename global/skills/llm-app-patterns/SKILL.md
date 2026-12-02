---
name: llm-app-patterns
description: Patterns for production-grade LLM features: provider-agnostic client, structured outputs, RAG with pgvector, LangGraph agents and tool calling, guardrails, evals, demo-mode fallback. Use when building or reviewing any AI/LLM code.
---

# LLM app patterns

Verify current SDK/model names with Context7 or official docs. Model names change often.

## 1. Provider-agnostic client (`backend/app/ai/llm.py`)
- One interface: `complete(messages, schema=None, tools=None, stream=False)`. Implement via LiteLLM or thin adapters for Gemini / Anthropic / OpenAI.
- Config by env: `LLM_PROVIDER`, `LLM_MODEL`, `LLM_MODEL_CHEAP`, `EMBEDDING_MODEL`. Dev on a free/cheap model; demo on the best one.
- Always: timeout (20-30s), 2 retries with backoff on 429/5xx, token/cost logging per call.

## 2. Structured outputs over free text
Define a Pydantic model for every LLM result the code consumes; use the provider's JSON-schema/structured-output mode or tool-calling; validate; on validation failure retry once with the error message.

## 3. RAG (Supabase pgvector)
Ingest: load → clean → chunk (~500-800 tokens, 10-15% overlap, keep headings/metadata) → embed in batches → upsert with `source`, `chunk_index`, metadata.
Query: embed question → `match_documents` top-k (5-8) → optional rerank → answer **with citations** (chunk ids/sources shown in UI). If top score is below threshold, say "not enough information" instead of guessing.

## 4. Agents (LangGraph)
- Model the flow as an explicit graph: typed state (TypedDict/Pydantic), nodes = steps, conditional edges = routing. Common shape: `plan → act (tool calls) → observe → critic/verify → respond`, with a max-iterations guard.
- Tools are plain typed Python functions with docstrings; validate tool args; tools never get raw secrets.
- Stream node/step events to the UI (SSE `step` events) so the demo shows the agent reasoning.
- Multi-agent only when roles genuinely differ (e.g. analyst + planner + critic); otherwise one agent with tools.

## 5. Guardrails
Input: length limits, prompt-injection heuristics on retrieved/uploaded text ("ignore previous instructions" → strip/flag). Output: schema validation, PII masking if relevant, refusal on out-of-scope.

## 6. Evals (`backend/evals/`)
- 20-40 golden cases in JSONL: input + expected properties (contains X, cites source Y, category = Z, numeric within tolerance).
- `uv run python -m evals.run` prints a score table + per-case failures. Use an LLM judge only for fuzzy criteria, with a fixed rubric.
- Report the number in the pitch ("92% on 30 test cases, median latency 2.1s").

## 7. Demo mode
`DEMO_MODE=true` → cache-first: responses keyed by hash(model + messages) stored in `backend/app/ai/cache/`; pre-warm by running the demo script once. The demo must survive dead wifi.

## 8. Observability (optional, impressive)
Trace every LLM call/graph run (Langfuse or LangSmith free tier) and show a trace screenshot in the architecture slide.

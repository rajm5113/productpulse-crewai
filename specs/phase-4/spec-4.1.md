# Spec 4.1 - LLM config (Groq via LiteLLM)

- **Phase:** 4 - LLM config + connectivity smoke test
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/llm.py`

## Objective
Provide factory helpers that build CrewAI `LLM` objects for the two Groq models, reading keys from the
environment / `.env` and allowing model overrides via env vars.

## IMPORTANT correction discovered here
CrewAI 1.14 made **LiteLLM optional**, and **Groq is not a native provider** - so `LLM(model="groq/...")`
fails with *"LiteLLM fallback package is not installed."* Fix: **`litellm==1.89.1` was added to
`requirements.txt`** (and `requirements.lock` regenerated, 176 packages). With litellm present, both Groq
models construct (`is_litellm=True`). This amends Phase 1's dependency list - noted in
`../phase-1/spec-1.2.review.md`.

## Acceptance criteria
- [x] `get_analyst_llm()` -> `LLM(groq/llama-3.3-70b-versatile)` (analysts + Critic).
- [x] `get_writer_llm()` -> `LLM(groq/llama-3.1-8b-instant)` (report writer).
- [x] Models overridable via `ANALYST_MODEL` / `WRITER_MODEL` env vars; keys via `.env` (`load_dotenv()`).
- [x] `groq_api_key_present()` / `serper_api_key_present()` helpers.
- [x] LLMs construct without an API key (key is only needed at call time).

## Result
PASS (2026-06-17): `analyst: groq/llama-3.3-70b-versatile | writer: groq/llama-3.1-8b-instant`, both
`is_litellm=True`. See `spec-4.review.md`.

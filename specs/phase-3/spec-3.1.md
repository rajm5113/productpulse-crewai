# Spec 3.1 - CSV tool: BaseTool subclass + Pydantic args schema

- **Phase:** 3 - Custom CSV feedback tool
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/tools/csv_feedback_tool.py`

## Objective
Define `CSVFeedbackTool(crewai.tools.BaseTool)` with a Pydantic `args_schema` so the Voice-of-Customer
agent can call it, plus a clear LLM-facing `name`/`description` and a `_run` that delegates to the
module-level `summarize_reviews_csv`.

## Acceptance criteria
- [x] `CSVFeedbackTool` subclasses `crewai.tools.BaseTool`.
- [x] `args_schema = CSVFeedbackInput` with fields `csv_path` (str) and `max_samples` (int, default 20).
- [x] `name` and a descriptive `description` are set; `_run` returns a string.
- [x] `tool.run(csv_path=..., max_samples=...)` works through the CrewAI tool interface.

## Result
PASS (2026-06-17): `tool.name='Customer Review CSV Summarizer'`, args `['csv_path','max_samples']`,
`tool.run(...)` returns a string. See `spec-3.review.md`.

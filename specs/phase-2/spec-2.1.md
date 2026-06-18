# Spec 2.1 - Pydantic data models (models.py)

- **Phase:** 2 - Data models (structured outputs)
- **Status:** IMPLEMENTED by Claude in-session  (field descriptions split into Spec 2.2; self-test split into Spec 2.3)
- **Depends on:** Phase 1 (venv + package skeleton)

## Objective
Define the typed Pydantic models that give the crew **structured outputs**. The structured models are
attached to their CrewAI tasks via `output_pydantic=...` so the LLM must return JSON matching the schema
(field descriptions double as instructions). Also define the **Flow state** carried through the Flow.

## Context (for an agent with no chat history)
Project = **ProductPulse**, a CrewAI 7-agent hybrid-Flow Business Analyst app (Python 3.13). Per
[`../../PROJECT_PLAN.md`](../../PROJECT_PLAN.md) §4/§6, tasks 2/3/5/7 produce structured output:
`CompetitorMatrix` (Competitive Intel), `VoCInsights` (Voice-of-Customer), `Backlog` (Backlog Specialist),
`CritiqueReport` (Critic / Red-Team). Pydantic v2 is installed (2.12.5).

## Environment
Implement and verify with the venv Python (`.venv\Scripts\python.exe`). ASCII-only source.

## Scope
- **In:** create `src/product_discovery/models.py` with all models below + a `DiscoveryState` Flow state.
- **Out:** no crew/flow/tool/UI code; models only (those are later phases).

## Deliverable(s)
- `src/product_discovery/models.py` defining:
  - **Input:** `ProductInput` (name, description, target_market).
  - **Competitive intel:** `Competitor`, `SWOT`, `CompetitorMatrix`.
  - **Voice of Customer:** `VoCTheme`, `VoCInsights` (total_reviews, overall_sentiment, average_rating,
    themes, top_pain_points, summary).
  - **Backlog:** `UserStory` (title, user_story, acceptance_criteria, MoSCoW, RICE inputs reach/impact/
    confidence/effort, plus a **computed** `rice_score`), `Backlog`.
  - **Critique (differentiator):** `CritiqueReport` (`risky_assumptions: list[str]`,
    `weak_requirements: list[str]`, `top_backlog_risk: str`, `confidence: float` 0-1, `verdict: str`).
  - **Flow state:** `DiscoveryState` - all fields defaulted so the Flow can instantiate an empty state and
    fill it as steps complete (inputs + market_brief + competitor_matrix + voc_insights + brd_markdown +
    backlog + report_markdown + critique).

## Detailed requirements
1. Pydantic v2 (`BaseModel`, `Field`, `computed_field`). Use `list[str]`, `X | None` (Python 3.13 syntax).
2. Every field has a clear `description=` (these steer the LLM through `output_pydantic`).
3. Constraints: sentiments via `Literal`; MoSCoW via `Literal`; RICE `confidence`/`average_rating`/critique
   `confidence` bounded (ge/le); `effort > 0`.
4. `UserStory.rice_score` is a `@computed_field` = `round((reach*impact*confidence)/effort, 1)` - derived,
   not LLM-provided.
5. `DiscoveryState` must be constructable with **no arguments** (CrewAI Flow instantiates it empty).
6. ASCII-only; module + model docstrings included.

## Acceptance criteria (checklist)
- [ ] `models.py` imports cleanly under the venv.
- [ ] Each structured model instantiates with dummy data and validates.
- [ ] `UserStory.rice_score` computes correctly (e.g. reach=1000, impact=2, confidence=0.8, effort=4 -> 400.0).
- [ ] `DiscoveryState()` works with no args.
- [ ] `CompetitorMatrix`, `VoCInsights`, `Backlog`, `CritiqueReport` each produce a JSON schema
      (`.model_json_schema()`), as required by `output_pydantic`.
- [ ] JSON round-trip (`model_dump_json` -> `model_validate_json`) works for each model.
- [ ] Source is ASCII-only.

## How to verify
From the project root, with the venv Python, instantiate dummy data for every model, check the computed
RICE score, empty Flow-state init, schema generation, and a JSON round-trip. Expected final line:
`models OK; rice_score=400.0; DiscoveryState empty-init OK; schemas OK`.

## Notes / handoff
- `rice_score` is computed (output-only), so the LLM is asked only for reach/impact/confidence/effort -
  avoids the model doing arithmetic.
- `DiscoveryState` flat input fields (not a nested required model) keep it Flow-instantiable with defaults.
- Implementation + verification output recorded in `spec-2.1.review.md`.

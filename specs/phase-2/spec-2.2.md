# Spec 2.2 - Field descriptions for LLM steering

- **Phase:** 2 - Data models (structured outputs)
- **Status:** IMPLEMENTED by Claude in-session
- **Depends on:** Spec 2.1 (models defined)
- **Same file as 2.1:** `src/product_discovery/models.py`

## Objective
Ensure **every field** on the LLM-facing (output_pydantic) models carries a clear `description=`. CrewAI
includes these descriptions in the JSON schema it sends the model, so they directly steer the quality and
shape of the structured output.

## Context (for an agent with no chat history)
Project = **ProductPulse** (CrewAI 7-agent Flow). Tasks 2/3/5/7 use `output_pydantic` with the models in
[`spec-2.1.md`](spec-2.1.md). The field descriptions are not cosmetic - they are the instructions the model
reads when filling each field. See [`../../PROJECT_PLAN.md`](../../PROJECT_PLAN.md) §4 (spec 2.2).

## Environment
Verify with the venv Python (`.venv\Scripts\python.exe`).

## Scope
- **In:** confirm `description=` on every field of the output models: `ProductInput`, `Competitor`,
  `SWOT`, `CompetitorMatrix`, `VoCTheme`, `VoCInsights`, `UserStory`, `Backlog`, `CritiqueReport`.
- **Out:** `DiscoveryState` is internal Flow state (never sent to the LLM), so its fields are intentionally
  exempt from this requirement.

## Acceptance criteria (checklist)
- [x] Every field on the 9 output models has a non-empty `description`.
- [x] Descriptions are actionable (say what to put in the field), not just the field name restated.
- [x] `DiscoveryState` correctly excluded (internal state).

## How to verify
```python
# venv python; iterate model_fields and assert each has a description
output_models = [ProductInput, Competitor, SWOT, CompetitorMatrix, VoCTheme,
                 VoCInsights, UserStory, Backlog, CritiqueReport]
missing = [f"{M.__name__}.{n}" for M in output_models
           for n, f in M.model_fields.items() if not (f.description or '').strip()]
assert not missing
```
Expected: `2.2 OK: all 42 fields across 9 output models have descriptions`

## Result
PASS - verified 2026-06-17 (`all 42 fields across 9 output models have descriptions`). Recorded in
`spec-2.2.review.md`.

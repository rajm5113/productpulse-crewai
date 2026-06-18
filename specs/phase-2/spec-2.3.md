# Spec 2.3 - Self-test (instantiate each model with dummy data)

- **Phase:** 2 - Data models (structured outputs)
- **Status:** IMPLEMENTED by Claude in-session
- **Depends on:** Spec 2.1 (models defined), Spec 2.2 (descriptions)
- **Same file as 2.1:** `src/product_discovery/models.py`

## Objective
Prove the models are usable end-to-end: every model instantiates with dummy data and validates, the
computed `rice_score` is correct, the JSON schemas generate (required by `output_pydantic`), JSON
round-trips, and the Flow state initializes empty.

## Context (for an agent with no chat history)
Project = **ProductPulse** (CrewAI 7-agent Flow). This is the safety net before the models are wired into
the crew (Phase 5). See [`../../PROJECT_PLAN.md`](../../PROJECT_PLAN.md) §4 (spec 2.3).

## Environment
Run with the venv Python (`.venv\Scripts\python.exe`) from the project root.

## Scope
- **In:** a self-test exercising every model in `models.py`.
- **Out:** no new product code; this is a verification step (no test file is committed unless desired).

## Acceptance criteria (checklist)
- [x] Each structured model instantiates with dummy data and validates.
- [x] `UserStory.rice_score` computes correctly (reach=1000, impact=2, confidence=0.8, effort=4 -> 400.0).
- [x] `CompetitorMatrix`, `VoCInsights`, `Backlog`, `CritiqueReport` each produce `.model_json_schema()`.
- [x] JSON round-trip (`model_dump_json` -> `model_validate_json`) works for each model.
- [x] `DiscoveryState()` initializes with no arguments.

## How to verify
Run the self-test snippet (instantiate dummy `CompetitorMatrix`, `VoCInsights`, `Backlog`/`UserStory`,
`CritiqueReport`, and empty `DiscoveryState`; assert `rice_score==400.0`; generate schemas; round-trip
JSON). Expected final line:
```
models OK; rice_score=400.0; DiscoveryState empty-init OK; schemas OK
```

## Result
PASS - verified 2026-06-17. Recorded in `spec-2.3.review.md`. (Optional follow-up: graduate this snippet
into a committed `tests/test_models.py` during Phase 8 polish.)

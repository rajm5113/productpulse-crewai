# Review - Spec 2.1 (models.py)

- **Reviewed:** 2026-06-17
- **Implemented by:** Claude (in-session, per user request)
- **Verdict:** REVIEWED / APPROVED (PASS)

## Acceptance criteria - all PASS
| # | Criterion | Result |
|---|-----------|--------|
| 1 | `models.py` imports cleanly (venv) | PASS |
| 2 | Each structured model instantiates with dummy data + validates | PASS |
| 3 | `UserStory.rice_score` computes correctly | PASS (reach=1000,impact=2,conf=0.8,effort=4 -> 400.0) |
| 4 | `DiscoveryState()` works with no args | PASS |
| 5 | `CompetitorMatrix/VoCInsights/Backlog/CritiqueReport` produce JSON schema | PASS |
| 6 | JSON round-trip works for each model | PASS |
| 7 | Source ASCII-only | PASS |

## Verification output (venv Python)
```
rice_score in dump: 400.0
models OK; rice_score=400.0; DiscoveryState empty-init OK; schemas OK
ASCII-only: True   lines: 181
```

## Models delivered (`src/product_discovery/models.py`)
- **Input:** `ProductInput`
- **Competitive intel (Task 2):** `Competitor`, `SWOT`, `CompetitorMatrix`
- **Voice of Customer (Task 3):** `VoCTheme`, `VoCInsights`
- **Backlog (Task 5):** `UserStory` (RICE inputs + **computed** `rice_score`), `Backlog`
- **Critique / red-team (Task 7):** `CritiqueReport` (risky_assumptions, weak_requirements,
  top_backlog_risk, confidence 0-1, verdict)
- **Flow state:** `DiscoveryState` (all-defaulted; Flow-instantiable)

## Engineering notes
- `rice_score` is a Pydantic `@computed_field` -> the LLM only supplies reach/impact/confidence/effort;
  the score is derived (no LLM arithmetic). It serializes in `model_dump()` but is not an input field.
- `Literal` constraints on sentiments + MoSCoW; bounded floats for confidence / average_rating / effort>0.
- `DiscoveryState` uses flat, defaulted input fields so CrewAI's Flow can instantiate empty state.

-> Phase 2 complete. Ready for Phase 3 (custom CSV feedback tool).

# Spec 6.2 - Render structured sections as Markdown tables

- **Phase:** 6 - Report assembly & export
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `utils/report_export.py`

## Objective
Render the Pydantic structured outputs into readable Markdown: a competitor table + SWOT, a VoC themes
table + pain points, a backlog table (incl. computed `rice_score`), and the critique (assumptions/weak-
requirements lists + a prominent confidence score and verdict).

## Acceptance criteria
- [x] Competitor table (name/positioning/pricing/strengths/weaknesses) + SWOT bullets.
- [x] VoC table (theme/sentiment/frequency/recommendation) + top pain points + summary.
- [x] Backlog table (#, title, MoSCoW, RICE score, acceptance criteria) - `rice_score` shown.
- [x] Critique renders confidence (`X.XX (NN%)`), verdict, risky assumptions, weak requirements, top risk.

## Result
PASS (2026-06-17): verified table rows incl. `| Trello |` and `| 1 | Fast boards | Must | 400.0 |`, and
`Confidence score: 0.62`. See `spec-6.review.md`.

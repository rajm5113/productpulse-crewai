# Spec 3.5 - Unit-test against data/sample_reviews.csv

- **Phase:** 3 - Custom CSV feedback tool
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/tools/csv_feedback_tool.py`

## Objective
Exercise the tool end-to-end on the bundled demo dataset and on edge cases, proving it returns a clean
digest and degrades gracefully - the Phase 3 "Done when" criterion.

## Acceptance criteria
- [x] `summarize_reviews_csv('data/sample_reviews.csv')` returns a clean digest (no crash).
- [x] The CrewAI tool interface (`CSVFeedbackTool().run(...)`) returns a string.
- [x] Edge cases (missing / empty / no-text-column) all return `NO_REVIEWS:` strings.

## Result
PASS (2026-06-17). Verified via an in-session smoke script. See `spec-3.review.md`.
Optional follow-up (Phase 8): graduate the smoke script into a committed `tests/test_csv_feedback_tool.py`.

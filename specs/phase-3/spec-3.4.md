# Spec 3.4 - Graceful degradation (no crashes)

- **Phase:** 3 - Custom CSV feedback tool
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/tools/csv_feedback_tool.py`

## Objective
The tool must never raise on bad input. For a missing file, an unreadable/parse-error CSV, an empty CSV,
or a CSV with no detectable text column, it returns a string beginning with `NO_REVIEWS:` and a short
instruction to proceed without review data - so the VoC agent (and the Flow) continue cleanly and note
the absence. This is what lets the customer-reviews CSV be **optional**.

## Acceptance criteria
- [x] Missing file -> `NO_REVIEWS: file not found ...`
- [x] Unreadable CSV -> `NO_REVIEWS: could not read CSV ...`
- [x] Empty CSV (no rows) -> `NO_REVIEWS: the CSV has no rows ...`
- [x] No detectable text column -> `NO_REVIEWS: no text/review column found ...`
- [x] No exception is raised in any of these cases.

## Result
PASS (2026-06-17): missing-file, empty, and numeric-only (no-text-column) inputs all returned
`NO_REVIEWS:` strings with no exceptions. See `spec-3.review.md`.

# Spec 3.2 - Load CSV with pandas + auto-detect columns

- **Phase:** 3 - Custom CSV feedback tool
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/tools/csv_feedback_tool.py`

## Objective
Read the CSV with pandas and auto-detect the **review-text column** (candidate names, then substring
match, then a fallback to the wordiest object column) and a **rating column** if present - so the tool
works on arbitrary review exports, not just our sample schema.

## Acceptance criteria
- [x] `pd.read_csv` loads the file.
- [x] Text column auto-detected via `_detect_column(_TEXT_CANDIDATES)` (+ wordiest-column fallback).
- [x] Rating column auto-detected via `_detect_column(_RATING_CANDIDATES)` when present.
- [x] On `data/sample_reviews.csv`: text col = `review_text`, rating col = `rating`.

## Result
PASS (2026-06-17): detected `Text column: 'review_text' | Rating column: 'rating'`. See `spec-3.review.md`.

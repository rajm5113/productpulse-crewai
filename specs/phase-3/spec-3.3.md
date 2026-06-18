# Spec 3.3 - Build the digest (counts, rating distribution, capped sample)

- **Phase:** 3 - Custom CSV feedback tool
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/tools/csv_feedback_tool.py`

## Objective
Produce a compact, **token-safe** digest: total review count, average rating + distribution (when a
rating column exists), and a length-capped **representative sample**. When ratings exist the sample is
biased to a spread of the **lowest- and highest-rated** reviews (pain points + delights), which gives the
VoC agent the strongest signal per token.

## Acceptance criteria
- [x] Digest reports total count, average rating, and a per-star distribution.
- [x] Reviews are truncated to `_MAX_LEN` (300 chars) and capped at `max_samples`.
- [x] With ratings, the sample includes both lowest- and highest-rated reviews (each prefixed `[N-star]`).

## Result
PASS (2026-06-17): on the sample - `Total reviews: 32`, `Average rating: 3.25`,
`distribution 1-star:4 ... 5-star:8`, and the 8-row sample contained four 1-star and four 5-star reviews.
See `spec-3.review.md`.

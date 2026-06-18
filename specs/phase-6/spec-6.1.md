# Spec 6.1 - Assemble the report Markdown (ordered)

- **Phase:** 6 - Report assembly & export
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `utils/report_export.py` (`assemble_markdown`)

## Objective
Stitch the `DiscoveryState` into one ordered Markdown document: title + a prominent red-team confidence
banner, then Executive Summary -> Market Research -> Competitive Analysis -> Voice of the Customer ->
Business Requirements Document -> Prioritized Backlog -> Red-Team Critique.

## Acceptance criteria
- [x] All sections present in the listed order.
- [x] A `> Red-Team Confidence: X.XX (NN%) - verdict` banner appears near the top (confidence is the hook).
- [x] Empty/None sections degrade to a clear placeholder (e.g. `_No market brief available._`).

## Result
PASS (2026-06-17): all section headings + the confidence banner present in the assembled output (1720
chars on the dummy state). See `spec-6.review.md`.

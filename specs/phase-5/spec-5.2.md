# Spec 5.2 - config/tasks.yaml (7 tasks)

- **Phase:** 5 - Hybrid orchestration
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/config/tasks.yaml`

## Objective
Define 7 tasks (description + expected_output) matching the agents. Research tasks reference product
inputs; synthesis tasks reference prior outputs (via context) and the research summaries (via inputs).
The Critic task explicitly produces a `CritiqueReport`.

## Acceptance criteria
- [x] 7 tasks: market_research_task, competitor_task, voc_task, brd_task, backlog_task, report_task,
      critique_task.
- [x] `voc_task` instructs the agent to call the CSV tool with `{reviews_csv_path}` and to return a valid
      empty analysis when the digest starts with `NO_REVIEWS:`.
- [x] `brd_task` injects `{market_brief}`, `{competitor_summary}`, `{voc_summary}`.
- [x] `critique_task` asks for risky assumptions, weak requirements, top-backlog risk, confidence (0-1), verdict.

## Result
PASS (2026-06-17): 7 tasks load. See `spec-5.review.md`.

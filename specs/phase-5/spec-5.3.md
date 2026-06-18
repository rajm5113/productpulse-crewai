# Spec 5.3 - crew.py (research crews + sequential synthesis crew)

- **Phase:** 5 - Hybrid orchestration
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/crew.py`

## Objective
Builders that assemble agents/tasks from YAML into crews: three single-agent **research crews**
(market, competitor, voc) and one **sequential synthesis crew** (BA -> Backlog -> Report -> Critic) with a
`max_rpm` throttle and the right tools attached.

## Acceptance criteria
- [x] `market_research_crew()`, `competitive_intel_crew()`, `voice_of_customer_crew()` each build a
      1-agent crew; competitor gets `ScrapeWebsiteTool` (+ Serper if key), voc gets `CSVFeedbackTool`.
- [x] `web_search_tool()` returns Serper only when `SERPER_API_KEY` is set (graceful no-key degrade).
- [x] `synthesis_crew()` builds 4 agents + 4 sequential tasks with `context` chaining and `max_rpm`
      (default 25, override via `CREW_MAX_RPM`); BA/Backlog/Critic use the 70b LLM, Report uses 8b.
- [x] `output_pydantic` set on competitor (CompetitorMatrix), voc (VoCInsights), backlog (Backlog),
      critique (CritiqueReport).

## Result
PASS (2026-06-17): research crews build (1 agent each), synthesis crew = 4 agents / 4 tasks / max_rpm 25;
voc tool = `Customer Review CSV Summarizer`; ci tools = `ScrapeWebsiteTool` (no Serper key). See
`spec-5.review.md`.

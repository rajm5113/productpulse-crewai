# Spec 5.4 - flow.py (hybrid CrewAI Flow)

- **Phase:** 5 - Hybrid orchestration
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/flow.py`

## Objective
`ProductDiscoveryFlow(Flow[DiscoveryState])` wiring the hybrid topology: `@start ingest` -> three async
parallel `@listen(ingest)` research branches -> `@listen(and_(...))` join -> sequential synthesis crew, with
the **Critic running last** in the chain. Results land in the typed `DiscoveryState`.

## Acceptance criteria
- [x] Three async research branches (`market_research`, `competitive_intel`, `voice_of_customer`) run
      concurrently via `kickoff_async`.
- [x] `@listen(and_(...))` join only fires after all three; `synthesize()` runs the sequential crew.
- [x] `synthesize` maps `out.tasks_output` -> `brd_markdown`, `backlog`, `report_markdown`, `critique`.
- [x] Research summaries are injected into the synthesis kickoff inputs.
- [x] `run_flow(...)` convenience returns the populated `DiscoveryState`.
- [x] Flow imports, instantiates, and `flow.plot()` runs without error.

## Result
PASS (structure) 2026-06-17: Flow instantiates, `plot()` OK, async-branch + `and_` join mechanism verified
on a no-LLM probe. End-to-end run is **Spec 5.6** (needs the user's Groq key). See `spec-5.review.md`.

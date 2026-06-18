# Review - Phase 5 (Hybrid Flow orchestration) - specs 5.1-5.6

- **Reviewed:** 2026-06-17
- **Implemented by:** Claude (in-session)
- **Files:** `config/agents.yaml`, `config/tasks.yaml`, `crew.py`, `flow.py`, `main.py`
- **Verdict:** APPROVED (structure) for 5.1-5.5; **5.6 (live run) pending the user's Groq key**

## Results
| Spec | Capability | Result |
|------|-----------|--------|
| 5.1 | 7 agents in agents.yaml | PASS (7 loaded) |
| 5.2 | 7 tasks in tasks.yaml | PASS (7 loaded) |
| 5.3 | research crews + sequential synthesis crew (max_rpm, tools, output_pydantic) | PASS |
| 5.4 | hybrid Flow (async parallel research -> and_ join -> sequential synthesis -> Critic) | PASS (structure) |
| 5.5 | CLI (main.py) + UTF-8 console fix | PASS (parser) |
| 5.6 | first full end-to-end run | PENDING (needs GROQ_API_KEY) |

## Verification output (no key)
```
agents/tasks loaded: 7 / 7
research crews (agents each): 1 1 1
synthesis crew agents/tasks/max_rpm: 4 4 25
voc agent tool: ['Customer Review CSV Summarizer']
ci agent tools (no serper key): ['ScrapeWebsiteTool']
flow.plot OK
CLI parser OK: TaskFlow | outdir: outputs
```

## Design / gotchas
- **Async parallelism confirmed** on a no-LLM probe: two async `@listen(start)` branches ran concurrently
  and `and_` joined them. The 3 research crews use `kickoff_async`.
- **Windows console fix:** CrewAI's event bus prints emoji (🌊/🔄/✅) which crash cp1252 (`'charmap' codec
  can't encode`). `main.py` forces UTF-8 stdout. The Streamlit app (Phase 7) is unaffected (web).
- Web search is **optional**: Serper is only attached when `SERPER_API_KEY` is set; otherwise research
  agents reason from model knowledge (no crash).
- `synthesis_crew` chains tasks via `context` (BRD -> Backlog -> Report -> Critic); the Critic reads the
  report and emits the `CritiqueReport` + confidence.

# Spec 5.6 - First full end-to-end run

- **Phase:** 5 - Hybrid orchestration
- **Status:** ✅ DONE - full live run completed end-to-end (2026-06-19, Gemini primary + Groq fallback)
- **Depends on:** 5.1-5.5

## Objective
Run the whole hybrid Flow on an example idea and confirm the 3 research branches execute concurrently and
the synthesis-then-critique chain runs in order, producing all 7 sections.

## Acceptance criteria
- [ ] `python -m src.product_discovery.main --name ... --description ... --reviews data/sample_reviews.csv`
      completes without error.
- [ ] Console shows the three research methods running before the join (parallel), then synthesize.
- [ ] A report appears in `outputs/<timestamp>_<product>/` with all 7 sections incl. the Red-Team Critique
      + confidence score.

## How to run (you, ~2 min after adding your key)
1. `Copy-Item .env.example .env` and paste your `GROQ_API_KEY` (and optionally `SERPER_API_KEY`).
2. `.venv\Scripts\python.exe scripts\check_setup.py`  -> expect `[PASS] Groq completion -> OK`.
3. `.venv\Scripts\python.exe -m src.product_discovery.main --name "TaskFlow" --description "a project-management app for small teams" --target-market "small software teams" --reviews data/sample_reviews.csv`
4. Open the newest folder under `outputs/`.

## Status note
All code (5.1-5.5) is implemented and structurally verified without a key (imports, crew/flow construction,
`flow.plot()`, CLI parsing). The only thing left is the live run, which needs your Groq key. Report the
result and Claude will record it here.

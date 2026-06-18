# Spec 5.5 - main.py (CLI entrypoint)

- **Phase:** 5 - Hybrid orchestration
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/main.py`

## Objective
A CLI that takes product inputs (+ optional reviews CSV), runs the Flow, and writes a report to
`outputs/`. Forces UTF-8 stdout so CrewAI's emoji logging does not crash the Windows console.

## Acceptance criteria
- [x] `argparse` options: `--name` (req), `--description` (req), `--target-market`, `--reviews`, `--outdir`.
- [x] Exits early with a clear message if `GROQ_API_KEY` is missing.
- [x] Calls `run_flow(...)` then `utils.report_export.export_report(...)`, prints output paths and the
      red-team confidence/verdict.
- [x] `sys.stdout.reconfigure(encoding="utf-8")` guard (Windows emoji fix).

## How to run (after adding your Groq key)
```
.venv\Scripts\python.exe -m src.product_discovery.main --name "TaskFlow" \
  --description "a project-management app for small teams" \
  --target-market "small software teams" --reviews data/sample_reviews.csv
```

## Result
PASS (parser/structure) 2026-06-17: `build_parser()` parses required args; default outdir `outputs`. Live
run is Spec 5.6. See `spec-5.review.md`.

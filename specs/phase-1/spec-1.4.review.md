# Review - Spec 1.4 (.gitignore)

- **Reviewed:** 2026-06-16
- **Verdict:** REVIEWED / APPROVED (PASS)

## Acceptance criteria - all PASS
| # | Criterion | Result |
|---|-----------|--------|
| 1 | `.gitignore` exists at root | PASS |
| 2 | Ignores `.venv/`, `.env`, `__pycache__/`, `*.py[cod]`, `/outputs/*` | PASS |
| 3 | Re-includes `!.env.example`, `!/outputs/.gitkeep`, `!/outputs/samples/` | PASS |
| 4 | ASCII-only content | PASS |
| 5 | No other files; no `git init` | PASS |

## Verification run (venv Python)
```
.venv\Scripts\python.exe -c "<ASCII + required-pattern check>"
  -> OK .gitignore valid, ASCII-only, all patterns present
```

-> Proceeding to **Spec 1.5 - data/sample_reviews.csv**.

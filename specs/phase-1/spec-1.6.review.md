# Review - Spec 1.6 (install deps into .venv + lock)

- **Reviewed:** 2026-06-17
- **Implemented by:** Claude (in-session, per user request)
- **Verdict:** REVIEWED / APPROVED (PASS)

## What was done
- `.venv\Scripts\python.exe -m pip install --upgrade pip` (exit 0)
- `.venv\Scripts\python.exe -m pip install -r requirements.txt` (exit 0) - **no resolver conflicts**;
  pandas 2.2.3 installed cleanly alongside crewai-tools 1.14.7.
- `pip freeze` -> `requirements.lock` (regenerated BOM-free, UTF-8, LF).

## Acceptance criteria - all PASS
| # | Criterion | Result |
|---|-----------|--------|
| 1 | `import crewai`, `crewai.__version__ == "1.14.7"` | PASS (`crewai 1.14.7`) |
| 2 | Import crewai_tools, streamlit, pandas, dotenv, markdown, xhtml2pdf | PASS (`IMPORTS OK`) |
| 3 | `pandas.__version__` starts `2.2` | PASS (`pandas 2.2.3`) |
| 4 | `crewai` CLI runs | PASS (`crewai version: 1.14.7`) |
| 5 | `requirements.lock` has `crewai==1.14.7`, `crewai-tools==1.14.7` | PASS |
| 6 | Nothing installed globally | PASS (all into `.venv`) |

## Verification output (venv Python)
```
crewai 1.14.7
pandas 2.2.3
IMPORTS OK
crewai version: 1.14.7
lock OK, 174 pinned packages
has BOM: False   first line: aiofiles==24.1.0
```

## Key transitive versions captured (from lock)
crewai/crewai-core/crewai-cli/crewai-tools 1.14.7, chromadb 1.1.1, litellm via openai 2.41.1,
pydantic 2.12.5, streamlit 1.58.0, pandas 2.2.3, reportlab 4.5.1 (under xhtml2pdf), onnxruntime 1.27.0.

## Notes
- `requirements.lock` is committed (reproducible env); `.venv/` is git-ignored.
- Environment is ready for Phase 2 (data models).

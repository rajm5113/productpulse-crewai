# Review - Phase 7 (Streamlit UI) - specs 7.1-7.5

- **Reviewed:** 2026-06-17
- **Implemented by:** Claude (in-session)
- **Files:** `app.py`, `scripts/make_sample.py`, `scripts/screenshot_app.py`, `outputs/samples/taskflow/*`
- **Verdict:** REVIEWED / APPROVED (PASS)

## Results
| Spec | Capability | Result |
|------|-----------|--------|
| 7.1 | sidebar + input form | PASS (boots, HTTP 200, rendered) |
| 7.2 | run + progress + clear rate-limit/error messaging | PASS |
| 7.3 | 7 result tabs + prominent confidence metric | PASS (58% metric + tables) |
| 7.4 | download md / html / json | PASS |
| 7.5 | "Run example" demo mode (cached, no API) + `?demo=1` | PASS (zero API calls) |

## Verification
- `streamlit run app.py` -> Uvicorn on :8533, HTTP 200, no import errors.
- Cached sample loads: TaskFlow, 4 competitors, 5 VoC themes, 6 backlog items, confidence 0.58.
- Screenshot of the rendered demo (`?demo=1`) saved to `docs/screenshots/app_demo.png` (CDP-driven, waits
  for render): shows the confidence metric, verdict, all 7 tabs, and Market content.

## Tooling added (reusable)
- `scripts/make_sample.py` - regenerates the committed demo sample.
- `scripts/screenshot_app.py` - drives headless Chrome via the DevTools Protocol, **waiting until the app
  actually renders** before capturing (plain `--screenshot` grabs Streamlit's blank loading shell). Doubles
  as the run/screenshot driver for the app.

## Note
The live in-app "Run analysis" path uses the same verified `run_flow`; it needs a higher-limit LLM key to
complete (Groq free tier rate-limits it - the UI now says so clearly). Demo mode is the always-works path.

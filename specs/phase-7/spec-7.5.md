# Spec 7.5 - "Run example" demo mode (cached, no API)

- **Phase:** 7 - Streamlit UI
- **Status:** IMPLEMENTED by Claude in-session
- **Files:** `app.py`, `scripts/make_sample.py`, `outputs/samples/taskflow/report.json`

## Objective
Provide a no-API demo so the app always works for recruiters regardless of LLM rate limits: a "Run example"
button (and a `?demo=1` URL param) that loads a pre-generated TaskFlow report instantly.

## Acceptance criteria
- [x] A committed sample exists at `outputs/samples/taskflow/report.json` (+ md/html/pdf).
- [x] "Run example (cached, no API)" loads it via `load_sample_state()` - no LLM calls.
- [x] `?demo=1` auto-loads the sample (handy for a shareable demo link / screenshots).
- [x] If the sample is missing, the UI shows a friendly note instead of erroring.

## Result
PASS (2026-06-17): `scripts/make_sample.py` generates the sample; the app renders it end-to-end with zero
API calls (verified via `?demo=1` screenshot). This is the reliable demo path given Groq free-tier limits.
See `spec-7.review.md`.

## Note
The sample is a representative, hand-authored DiscoveryState matching the crew's schema. It can be
regenerated from a real crew run once a higher-limit LLM key (Gemini free or Groq Dev) is configured:
`... -m src.product_discovery.main --name TaskFlow ... --outdir outputs/samples`.

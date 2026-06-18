# Spec 4.2 - Connectivity smoke test (scripts/check_setup.py)

- **Phase:** 4 - LLM config + connectivity smoke test
- **Status:** IMPLEMENTED by Claude in-session (live Groq call pending the user's key)
- **File:** `scripts/check_setup.py`

## Objective
A standalone script that verifies the environment is ready: GROQ_API_KEY set, a tiny **real** Groq
completion succeeds, and SERPER_API_KEY presence (optional). Prints clear `[PASS]/[FAIL]/[WARN]` lines and
exits non-zero on failure.

## Acceptance criteria
- [x] Runs as `.venv\Scripts\python.exe scripts\check_setup.py` (adds project root to `sys.path`).
- [x] Reports `[PASS] GROQ_API_KEY found` or a clear `[FAIL]` with how to fix.
- [x] Attempts a live `LLM.call("Reply with exactly: OK")` only when the key is present.
- [x] Reports Serper key as `[PASS]`/`[WARN]` (optional).
- [x] Exits 0 on success, non-zero on failure; **never crashes** when keys are missing.
- [ ] `[PASS] Groq completion -> OK` -> **pending: requires the user's GROQ_API_KEY in `.env`.**

## Result
PARTIAL PASS (2026-06-17): with no `.env`, the script ran and correctly printed
`[FAIL] GROQ_API_KEY not set ...` + `[WARN] SERPER_API_KEY not set ...` and exited 1 (no crash). The live
completion check is verified to *trigger* only with a key present - run it after adding your key. See
`spec-4.review.md`.

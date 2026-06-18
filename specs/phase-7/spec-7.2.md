# Spec 7.2 - Run button + progress + clear error/rate-limit messaging

- **Phase:** 7 - Streamlit UI
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `app.py`

## Objective
Wire the "Run analysis" button to execute the Flow with visible progress, and surface errors clearly -
especially Groq rate limits, which must show actionable guidance (never a cryptic crash, never a silent
quality downgrade).

## Acceptance criteria
- [x] Run validates a Groq key + non-empty inputs before running.
- [x] Uploaded CSV is saved and its path passed to `run_flow`.
- [x] Progress shown via `st.status` while the crew runs.
- [x] On Groq rate limit: `st.error(RATE_LIMIT_HELP)` (upgrade tier / swap key) instead of a traceback.
- [x] On other errors: `st.exception` for debugging.

## Result
PASS (2026-06-17): rate-limit branch uses `is_rate_limit_error` + `RATE_LIMIT_HELP` (shared with the CLI).
Verified the helper detects Groq TPM errors. See `spec-7.review.md`.

# Spec 4.3 - Document expected output in the script header

- **Phase:** 4 - LLM config + connectivity smoke test
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `scripts/check_setup.py` (module docstring)

## Objective
The smoke-test script's header must document how to run it and the exact expected output for both the
key-present and key-absent cases, so a future reader (or recruiter) knows what "good" looks like.

## Acceptance criteria
- [x] Header shows the run command (`.venv\Scripts\python.exe scripts\check_setup.py`).
- [x] Header shows expected output WITH a valid key (`[PASS] GROQ_API_KEY found`, `Groq completion -> OK`, ...).
- [x] Header shows expected output WITHOUT a key (`[FAIL] ...`, exits non-zero, no crash).

## Result
PASS (2026-06-17): the docstring documents usage and both expected outcomes. See `spec-4.review.md`.

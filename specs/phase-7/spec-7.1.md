# Spec 7.1 - Streamlit layout (sidebar + input form)

- **Phase:** 7 - Streamlit UI
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `app.py`

## Objective
Lay out the app: a sidebar (key status, model display, `max_rpm` throttle) and a main input form
(product name, one-line description, target market, optional reviews-CSV upload).

## Acceptance criteria
- [x] Sidebar shows GROQ/SERPER key status and the configured analyst/writer models.
- [x] Sidebar `max_rpm` slider writes `CREW_MAX_RPM` env.
- [x] Main form: product name, description, target market, CSV uploader, and a primary "Run analysis" button.
- [x] App boots without import errors.

## Result
PASS (2026-06-17): `streamlit run app.py` -> Uvicorn on :8533, HTTP 200; screenshot
(`docs/screenshots/app_demo.png`) shows the sidebar + form rendered. See `spec-7.review.md`.

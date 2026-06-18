# Spec 7.4 - Download buttons (Markdown / HTML / JSON)

- **Phase:** 7 - Streamlit UI
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `app.py` (Full Report tab)

## Objective
Let the user download the assembled report from the UI in Markdown, HTML, and JSON.

## Acceptance criteria
- [x] "Download Markdown" -> `assemble_markdown(state)` (text/markdown).
- [x] "Download HTML" -> `to_html(...)` (text/html).
- [x] "Download JSON" -> `state.model_dump(mode="json")` (application/json).
- [x] Buttons appear under the Full Report tab.

## Result
PASS (2026-06-17): three `st.download_button`s wired to the shared `report_export` helpers (PDF remains a
CLI/`export_report` artifact). See `spec-7.review.md`.

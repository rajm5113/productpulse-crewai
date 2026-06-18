# Spec 6.4 - Save into outputs/<timestamp>_<product>/

- **Phase:** 6 - Report assembly & export
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `utils/report_export.py` (`export_report`)

## Objective
Write the exported files into a uniquely named run folder under the output directory:
`outputs/<YYYYMMDD_HHMMSS>_<product-slug>/` containing `report.md`, `report.html`, `report.json`
(+ `report.pdf`).

## Acceptance criteria
- [x] A timestamped, slugified folder is created (`mkdir(parents=True, exist_ok=True)`).
- [x] `report.md`, `report.html`, `report.json` (+ `report.pdf`) land inside it.
- [x] `export_report` returns a dict of `{format: path}`.

## Result
PASS (2026-06-17): export wrote `report.md / report.html / report.json / report.pdf` into a timestamped
folder; returned the path dict. See `spec-6.review.md`.

## Note
`outputs/` is git-ignored except `outputs/samples/` (Spec 1.4). A committed sample report under
`outputs/samples/` will be produced in Phase 8 (recruiter polish).

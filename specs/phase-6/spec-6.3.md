# Spec 6.3 - Export helpers (md / html / json / pdf)

- **Phase:** 6 - Report assembly & export
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `utils/report_export.py` (`to_html`, `export_report`)

## Objective
Export the assembled report to Markdown, styled HTML (via `markdown` with the tables extension), JSON (the
raw structured `DiscoveryState`), and best-effort PDF (via `xhtml2pdf`).

## Acceptance criteria
- [x] `.md` written (the assembled Markdown).
- [x] `.html` written (styled; tables render; confidence banner highlighted).
- [x] `.json` written (`state.model_dump(mode="json")`, round-trippable).
- [x] `.pdf` written when `xhtml2pdf` succeeds; on failure a `pdf_error` is returned instead of raising.

## Result
PASS (2026-06-17): all four files written; **PDF succeeded** (`pdf_error: none`); JSON round-trip confirmed
`product_name=TaskFlow`, `critique.confidence=0.62`. See `spec-6.review.md`.

# Spec 7.3 - Tabbed results + prominent confidence metric

- **Phase:** 7 - Streamlit UI
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `app.py` (`render_results`)

## Objective
Render results in tabs (Market | Competitors | Voice of Customer | BRD | Backlog | Critique | Full Report),
with the structured sections as real tables, and surface the Critic's **confidence score prominently** as a
metric/badge near the top (the eye-catching bit).

## Acceptance criteria
- [x] A `st.metric("Red-Team Confidence", "NN%")` + verdict banner renders above the tabs.
- [x] Competitors tab: competitor `st.dataframe` + a 4-column SWOT.
- [x] Voice of Customer tab: metrics (reviews/sentiment/avg) + themes table + pain points.
- [x] Backlog tab: a dataframe incl. computed `rice_score`.
- [x] Critique tab: confidence metric, verdict, assumptions, weak requirements, top risk.
- [x] Full Report tab: assembled Markdown.

## Result
PASS (2026-06-17): screenshot shows "Red-Team Confidence 58%" + verdict + all 7 tabs; sample renders 4
competitors / 5 VoC themes / 6 backlog items. See `spec-7.review.md`.

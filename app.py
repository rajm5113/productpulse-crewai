"""ProductPulse - Streamlit UI.

Run from the project root (inside the venv):
    .venv\\Scripts\\python.exe -m streamlit run app.py

Two modes:
  - Live analysis: enter a product idea (+ optional reviews CSV) and run the 7-agent
    hybrid Flow (needs GROQ_API_KEY; SERPER_API_KEY optional for web search).
  - Demo (cached): loads a pre-generated sample report with no API calls - always works.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()

import os  # noqa: E402

from src.product_discovery.models import DiscoveryState  # noqa: E402  (pydantic only - light)
from utils.report_export import assemble_markdown, to_html  # noqa: E402  (markdown only - light)


# Lightweight env helpers so the demo path does NOT import the heavy CrewAI stack at startup
# (keeps Streamlit Cloud cold-start fast/robust; the crew is imported lazily on "Run analysis").
def _gemini_present() -> bool:
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def _groq_present() -> bool:
    return bool(os.getenv("GROQ_API_KEY", "").strip())


def _serper_present() -> bool:
    return bool(os.getenv("SERPER_API_KEY", "").strip())


def _analyst_model() -> str:
    return os.getenv("ANALYST_MODEL", "gemini/gemini-2.5-flash")


def _writer_model() -> str:
    return os.getenv("WRITER_MODEL", "gemini/gemini-2.5-flash")

SAMPLE_PATH = ROOT / "outputs" / "samples" / "taskflow" / "report.json"

st.set_page_config(page_title="ProductPulse", page_icon=":bar_chart:", layout="wide")


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def load_sample_state() -> DiscoveryState | None:
    if SAMPLE_PATH.exists():
        data = json.loads(SAMPLE_PATH.read_text(encoding="utf-8"))
        return DiscoveryState.model_validate(data)
    return None


def competitor_df(cm) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Competitor": c.name,
                "Positioning": c.positioning,
                "Pricing": c.pricing,
                "Strengths": "; ".join(c.strengths),
                "Weaknesses": "; ".join(c.weaknesses),
            }
            for c in cm.competitors
        ]
    )


def voc_df(voc) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Theme": t.theme,
                "Sentiment": t.sentiment,
                "Frequency": t.frequency,
                "Recommendation": t.recommendation,
            }
            for t in voc.themes
        ]
    )


def backlog_df(bl) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "#": i,
                "Title": s.title,
                "MoSCoW": s.moscow,
                "RICE": s.rice_score,
                "Reach": s.reach,
                "Impact": s.impact,
                "Confidence": s.confidence,
                "Effort": s.effort,
                "Acceptance criteria": "; ".join(s.acceptance_criteria),
            }
            for i, s in enumerate(bl.items, 1)
        ]
    )


def render_results(state: DiscoveryState) -> None:
    # Headline confidence metric (the eye-catching bit)
    if state.critique is not None:
        c1, c2 = st.columns([1, 3])
        c1.metric("Red-Team Confidence", f"{round(state.critique.confidence * 100)}%")
        c2.info(f"**Verdict:** {state.critique.verdict}")

    tabs = st.tabs(
        ["Market", "Competitors", "Voice of Customer", "BRD", "Backlog", "Critique", "Full Report"]
    )

    with tabs[0]:
        st.markdown(state.market_brief or "_No market brief available._")

    with tabs[1]:
        cm = state.competitor_matrix
        if cm and cm.competitors:
            st.dataframe(competitor_df(cm), use_container_width=True, hide_index=True)
            s = cm.swot
            cols = st.columns(4)
            cols[0].markdown("**Strengths**\n\n" + "\n".join(f"- {x}" for x in s.strengths))
            cols[1].markdown("**Weaknesses**\n\n" + "\n".join(f"- {x}" for x in s.weaknesses))
            cols[2].markdown("**Opportunities**\n\n" + "\n".join(f"- {x}" for x in s.opportunities))
            cols[3].markdown("**Threats**\n\n" + "\n".join(f"- {x}" for x in s.threats))
            if cm.summary:
                st.caption(cm.summary)
        else:
            st.markdown("_No competitor analysis available._")

    with tabs[2]:
        voc = state.voc_insights
        if voc and voc.total_reviews:
            m = st.columns(3)
            m[0].metric("Reviews", voc.total_reviews)
            m[1].metric("Sentiment", voc.overall_sentiment)
            m[2].metric("Avg rating", voc.average_rating if voc.average_rating is not None else "n/a")
            if voc.themes:
                st.dataframe(voc_df(voc), use_container_width=True, hide_index=True)
            st.markdown("**Top pain points:**\n\n" + "\n".join(f"- {p}" for p in voc.top_pain_points))
            if voc.summary:
                st.caption(voc.summary)
        else:
            st.markdown("_No customer reviews were provided._")

    with tabs[3]:
        st.markdown(state.brd_markdown or "_No BRD available._")

    with tabs[4]:
        if state.backlog and state.backlog.items:
            st.dataframe(backlog_df(state.backlog), use_container_width=True, hide_index=True)
            if state.backlog.notes:
                st.caption(state.backlog.notes)
        else:
            st.markdown("_No backlog generated._")

    with tabs[5]:
        cr = state.critique
        if cr:
            st.metric("Confidence score", f"{cr.confidence:.2f} ({round(cr.confidence * 100)}%)")
            st.markdown(f"**Verdict:** {cr.verdict}")
            st.markdown("**Riskiest assumptions:**\n\n" + "\n".join(f"- {x}" for x in cr.risky_assumptions))
            st.markdown("**Weakest requirements:**\n\n" + "\n".join(f"- {x}" for x in cr.weak_requirements))
            st.markdown(f"**Why the top backlog item might fail:** {cr.top_backlog_risk}")
        else:
            st.markdown("_No critique available._")

    with tabs[6]:
        md = assemble_markdown(state)
        st.markdown(md)
        st.divider()
        d1, d2, d3 = st.columns(3)
        d1.download_button("Download Markdown", md, file_name="productpulse_report.md", mime="text/markdown")
        d2.download_button("Download HTML", to_html(md), file_name="productpulse_report.html", mime="text/html")
        d3.download_button(
            "Download JSON",
            json.dumps(state.model_dump(mode="json"), indent=2, ensure_ascii=False),
            file_name="productpulse_report.json",
            mime="application/json",
        )


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.header("ProductPulse")
    st.caption("AI Business Analyst Crew (CrewAI)")
    st.subheader("Environment")
    st.write(("OK " if _gemini_present() else "(set for live) ") + "GEMINI_API_KEY")
    st.write(("OK " if _groq_present() else "(fallback) ") + "GROQ_API_KEY")
    st.write(("OK " if _serper_present() else "(optional) ") + "SERPER_API_KEY")
    st.subheader("Models")
    st.code(f"primary: {_analyst_model()}\nwriter:  {_writer_model()}")
    max_rpm = st.slider(
        "max_rpm (LLM requests/min throttle)", 5, 60, 25,
        help="Caps LLM API requests per minute; CrewAI waits to stay under it. Lower = safer on free tiers (slower); higher = faster.",
    )
    import os as _os

    _os.environ["CREW_MAX_RPM"] = str(max_rpm)


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
st.title("ProductPulse - AI Business Analyst Crew")
st.caption(
    "Enter a product idea and (optionally) upload customer reviews. A 7-agent hybrid CrewAI Flow runs "
    "market research, competitor analysis, and voice-of-customer in parallel, then writes a BRD, a "
    "prioritized backlog, and a red-team critique with a confidence score."
)

if "result_state" not in st.session_state:
    st.session_state.result_state = None

# Allow ?demo=1 to auto-load the cached sample (handy for sharing a live demo / screenshots).
if st.session_state.result_state is None and st.query_params.get("demo"):
    _sample = load_sample_state()
    if _sample is not None:
        st.session_state.result_state = _sample

col_form, col_demo = st.columns([3, 1])
with col_form:
    with st.form("inputs"):
        name = st.text_input("Product / feature name", value="TaskFlow")
        description = st.text_input("One-line description", value="a project-management app for small teams")
        target_market = st.text_input("Target market / persona", value="small software teams")
        uploaded = st.file_uploader("Customer reviews CSV (optional)", type=["csv"])
        run_live = st.form_submit_button("Run analysis (live)", type="primary")

with col_demo:
    st.write("")
    st.write("")
    demo = st.button("Run example (cached, no API)")
    st.caption("Loads a pre-generated TaskFlow report instantly.")

if demo:
    sample = load_sample_state()
    if sample is None:
        st.warning("No cached sample found yet (outputs/samples/taskflow/report.json). Run a live analysis first.")
    else:
        st.session_state.result_state = sample

if run_live:
    if not (_gemini_present() or _groq_present()):
        st.error("No LLM key set. Add GEMINI_API_KEY (primary) and/or GROQ_API_KEY (fallback) to .env, then restart.")
    elif not name.strip() or not description.strip():
        st.error("Please provide at least a product name and a description.")
    else:
        reviews_path = ""
        if uploaded is not None:
            tmp = ROOT / "outputs" / "_uploads"
            tmp.mkdir(parents=True, exist_ok=True)
            reviews_path = str(tmp / uploaded.name)
            Path(reviews_path).write_bytes(uploaded.getbuffer())
        with st.status("Running the 7-agent crew (parallel research -> synthesis -> red-team)...", expanded=True) as status:
            st.write("Research agents (market / competitors / voice-of-customer) run in parallel...")
            # Heavy imports happen here (not at startup) so the demo path stays light.
            from src.product_discovery.flow import run_flow
            from src.product_discovery.llm import RATE_LIMIT_HELP, is_rate_limit_error

            try:
                state = run_flow(name, description, target_market, reviews_path)
                st.session_state.result_state = state
                status.update(label="Done.", state="complete")
            except Exception as exc:  # noqa: BLE001
                if is_rate_limit_error(exc):
                    status.update(label="LLM rate/quota limit hit.", state="error")
                    st.error(RATE_LIMIT_HELP)
                    st.caption(f"Original error: {exc}")
                else:
                    status.update(label="Run failed.", state="error")
                    st.exception(exc)

if st.session_state.result_state is not None:
    st.divider()
    render_results(st.session_state.result_state)

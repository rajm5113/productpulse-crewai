"""Assemble and export the ProductPulse report from a populated DiscoveryState.

Produces one Markdown document (structured sections rendered as tables) and exports
it to Markdown, HTML, JSON, and (best-effort) PDF under outputs/<timestamp>_<product>/.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

import markdown as _md


# --------------------------------------------------------------------------- #
# Section renderers (structured -> Markdown)
# --------------------------------------------------------------------------- #
def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-") or "report"


def _competitor_section(cm) -> str:
    if not cm or not cm.competitors:
        return "_No competitor analysis available._"
    rows = ["| Competitor | Positioning | Pricing | Strengths | Weaknesses |",
            "|---|---|---|---|---|"]
    for c in cm.competitors:
        rows.append(
            f"| {c.name} | {c.positioning or '-'} | {c.pricing or '-'} | "
            f"{'; '.join(c.strengths) or '-'} | {'; '.join(c.weaknesses) or '-'} |"
        )
    s = cm.swot
    swot = (
        "\n\n**SWOT (our product)**\n\n"
        f"- **Strengths:** {'; '.join(s.strengths) or '-'}\n"
        f"- **Weaknesses:** {'; '.join(s.weaknesses) or '-'}\n"
        f"- **Opportunities:** {'; '.join(s.opportunities) or '-'}\n"
        f"- **Threats:** {'; '.join(s.threats) or '-'}\n"
    )
    summary = f"\n{cm.summary}\n" if cm.summary else ""
    return "\n".join(rows) + swot + summary


def _voc_section(voc) -> str:
    if not voc or voc.total_reviews == 0:
        return "_No customer reviews were provided._"
    head = (
        f"**Reviews analyzed:** {voc.total_reviews} &nbsp;|&nbsp; "
        f"**Overall sentiment:** {voc.overall_sentiment}"
        + (f" &nbsp;|&nbsp; **Avg rating:** {voc.average_rating}" if voc.average_rating is not None else "")
    )
    rows = ["", "", "| Theme | Sentiment | Frequency | Recommendation |", "|---|---|---|---|"]
    for t in voc.themes:
        rows.append(f"| {t.theme} | {t.sentiment} | {t.frequency} | {t.recommendation or '-'} |")
    pains = "\n".join(f"- {p}" for p in voc.top_pain_points) or "- (none)"
    return head + "\n".join(rows) + f"\n\n**Top pain points:**\n{pains}\n\n{voc.summary}"


def _backlog_section(bl) -> str:
    if not bl or not bl.items:
        return "_No backlog generated._"
    rows = ["| # | Title | MoSCoW | RICE | Acceptance criteria |", "|---|---|---|---|---|"]
    for i, story in enumerate(bl.items, 1):
        ac = "; ".join(story.acceptance_criteria) or "-"
        rows.append(f"| {i} | {story.title} | {story.moscow} | {story.rice_score} | {ac} |")
    notes = f"\n\n_{bl.notes}_" if bl.notes else ""
    return "\n".join(rows) + notes


def _critique_section(cr) -> str:
    if not cr:
        return "_No critique available._"
    ra = "\n".join(f"- {x}" for x in cr.risky_assumptions) or "- (none)"
    wr = "\n".join(f"- {x}" for x in cr.weak_requirements) or "- (none)"
    return (
        f"**Confidence score: {cr.confidence:.2f} ({round(cr.confidence * 100)}%)**\n\n"
        f"**Verdict:** {cr.verdict}\n\n"
        f"**Riskiest assumptions:**\n{ra}\n\n"
        f"**Weakest requirements:**\n{wr}\n\n"
        f"**Why the top backlog item might fail:** {cr.top_backlog_risk}"
    )


# --------------------------------------------------------------------------- #
# Assembly + export
# --------------------------------------------------------------------------- #
def assemble_markdown(state) -> str:
    title = state.product_name or "Product"
    parts = [f"# ProductPulse Report: {title}", ""]
    if state.product_description:
        sub = f"_{state.product_description}_"
        if state.target_market:
            sub += f" &nbsp;&middot;&nbsp; Target market: {state.target_market}"
        parts += [sub, ""]
    if state.critique is not None:
        parts += [
            f"> **Red-Team Confidence: {state.critique.confidence:.2f} "
            f"({round(state.critique.confidence * 100)}%)** - {state.critique.verdict}",
            "",
        ]

    parts += ["## Executive Summary",
              "", (state.report_markdown.strip() if state.report_markdown else "_No summary available._"), ""]
    parts += ["## Market Research",
              "", (state.market_brief.strip() if state.market_brief else "_No market brief available._"), ""]
    parts += ["## Competitive Analysis", "", _competitor_section(state.competitor_matrix), ""]
    parts += ["## Voice of the Customer", "", _voc_section(state.voc_insights), ""]
    parts += ["## Business Requirements Document",
              "", (state.brd_markdown.strip() if state.brd_markdown else "_No BRD available._"), ""]
    parts += ["## Prioritized Backlog", "", _backlog_section(state.backlog), ""]
    parts += ["## Red-Team Critique", "", _critique_section(state.critique), ""]
    return "\n".join(parts)


def to_html(markdown_text: str) -> str:
    body = _md.markdown(markdown_text, extensions=["tables", "fenced_code", "sane_lists"])
    style = (
        "body{font-family:Segoe UI,Arial,sans-serif;max-width:900px;margin:2rem auto;"
        "padding:0 1rem;line-height:1.55;color:#1f2937}"
        "table{border-collapse:collapse;width:100%;margin:1rem 0}"
        "th,td{border:1px solid #d1d5db;padding:6px 10px;text-align:left;vertical-align:top}"
        "th{background:#f3f4f6}h1{border-bottom:2px solid #e5e7eb;padding-bottom:.3rem}"
        "h2{color:#111827;margin-top:2rem}blockquote{background:#fef3c7;border-left:4px solid #f59e0b;"
        "margin:1rem 0;padding:.6rem 1rem}"
    )
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>ProductPulse Report</title>"
        f"<style>{style}</style></head><body>{body}</body></html>"
    )


def export_report(state, outdir: str = "outputs", make_pdf: bool = True) -> dict:
    """Write report.md / report.html / report.json (+ report.pdf) and return the paths."""
    md_text = assemble_markdown(state)
    html_text = to_html(md_text)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder = Path(outdir) / f"{stamp}_{_slug(state.product_name)}"
    folder.mkdir(parents=True, exist_ok=True)

    paths: dict[str, str] = {}
    (folder / "report.md").write_text(md_text, encoding="utf-8")
    paths["markdown"] = str(folder / "report.md")
    (folder / "report.html").write_text(html_text, encoding="utf-8")
    paths["html"] = str(folder / "report.html")
    (folder / "report.json").write_text(
        json.dumps(state.model_dump(mode="json"), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    paths["json"] = str(folder / "report.json")

    if make_pdf:
        try:
            from xhtml2pdf import pisa

            with (folder / "report.pdf").open("wb") as fh:
                pisa.CreatePDF(html_text, dest=fh, encoding="utf-8")
            paths["pdf"] = str(folder / "report.pdf")
        except Exception as exc:  # noqa: BLE001  - PDF is best-effort
            paths["pdf_error"] = str(exc)
    return paths

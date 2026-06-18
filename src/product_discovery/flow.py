"""ProductPulse hybrid CrewAI Flow.

Topology:
    @start ingest
        |-- market_research      (parallel)
        |-- competitive_intel    (parallel)
        |-- voice_of_customer    (parallel)
        +-- and_(...) -> synthesize  (sequential crew: BA -> Backlog -> Report -> Critic)

The three research branches are async and run concurrently; the join waits for all
three, then runs the sequential synthesis crew. Results land in the typed DiscoveryState.
"""

from __future__ import annotations

import os
import time

from crewai.flow.flow import Flow, and_, listen, start

from . import crew as C
from .models import CompetitorMatrix, DiscoveryState, VoCInsights

# Free-tier pacing: sleep this many seconds before each agent so per-minute LLM limits are not hit.
# Default 0 (off, fast - for paid tiers). Set PRODUCTPULSE_PACE_SECONDS=18 to run smoothly on free keys.
_PACE_SECONDS = float(os.getenv("PRODUCTPULSE_PACE_SECONDS", "0"))


def _pace() -> None:
    if _PACE_SECONDS > 0:
        time.sleep(_PACE_SECONDS)


def _competitor_summary(cm: CompetitorMatrix | None) -> str:
    if not cm or not cm.competitors:
        return "No competitor analysis available."
    names = ", ".join(c.name for c in cm.competitors)
    return f"Competitors: {names}. {cm.summary}".strip()


def _voc_summary(voc: VoCInsights | None) -> str:
    if not voc or voc.total_reviews == 0:
        return "No customer reviews were provided."
    pains = "; ".join(voc.top_pain_points[:5])
    return (
        f"{voc.total_reviews} reviews, overall sentiment {voc.overall_sentiment}. "
        f"Top pain points: {pains}. {voc.summary}"
    ).strip()


class ProductDiscoveryFlow(Flow[DiscoveryState]):
    """Hybrid Flow: 3 research agents in parallel, joined into a sequential synthesis crew."""

    def _research_inputs(self) -> dict:
        return {
            "product_name": self.state.product_name,
            "product_description": self.state.product_description,
            "target_market": self.state.target_market or "a general audience",
            "reviews_csv_path": self.state.reviews_csv_path or "",
        }

    @start()
    def ingest(self):
        # DiscoveryState is populated from kickoff(inputs=...); this is the entry trigger.
        return "research"

    # The three research branches are independent (fan-out topology), but we execute them
    # SEQUENTIALLY rather than concurrently: free-tier LLMs cap requests-per-minute, and a
    # 3-way parallel tool-use burst blows past that. Sequential keeps calls under the RPM
    # without touching output quality. On a paid tier these can use kickoff_async for true
    # parallelism.
    @listen(ingest)
    def market_research(self):
        _pace()
        out = C.market_research_crew().kickoff(inputs=self._research_inputs())
        self.state.market_brief = out.raw or ""

    @listen(ingest)
    def competitive_intel(self):
        _pace()
        out = C.competitive_intel_crew().kickoff(inputs=self._research_inputs())
        if out.pydantic is not None:
            self.state.competitor_matrix = out.pydantic

    @listen(ingest)
    def voice_of_customer(self):
        _pace()
        out = C.voice_of_customer_crew().kickoff(inputs=self._research_inputs())
        if out.pydantic is not None:
            self.state.voc_insights = out.pydantic

    @listen(and_(market_research, competitive_intel, voice_of_customer))
    def synthesize(self):
        _pace()
        inputs = dict(self._research_inputs())
        inputs["market_brief"] = self.state.market_brief or "No market brief available."
        inputs["competitor_summary"] = _competitor_summary(self.state.competitor_matrix)
        inputs["voc_summary"] = _voc_summary(self.state.voc_insights)

        out = C.synthesis_crew().kickoff(inputs=inputs)
        brd, backlog, report, critique = out.tasks_output  # order matches synthesis_crew tasks
        self.state.brd_markdown = brd.raw or ""
        if backlog.pydantic is not None:
            self.state.backlog = backlog.pydantic
        self.state.report_markdown = report.raw or ""
        if critique.pydantic is not None:
            self.state.critique = critique.pydantic
        return "done"


def run_flow(product_name: str, product_description: str,
             target_market: str = "", reviews_csv_path: str = "") -> DiscoveryState:
    """Kick off the flow with the given inputs and return the populated DiscoveryState."""
    flow = ProductDiscoveryFlow()
    flow.kickoff(inputs={
        "product_name": product_name,
        "product_description": product_description,
        "target_market": target_market,
        "reviews_csv_path": reviews_csv_path,
    })
    return flow.state

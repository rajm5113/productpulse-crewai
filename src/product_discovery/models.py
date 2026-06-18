"""Pydantic data models for ProductPulse.

These define the typed, structured outputs the crew produces. The structured
models (CompetitorMatrix, VoCInsights, Backlog, CritiqueReport) are attached to
their CrewAI tasks via ``output_pydantic=...``, so the LLM must return JSON that
matches these schemas. The field descriptions below double as instructions to
the model. ``DiscoveryState`` is the shared state carried through the CrewAI Flow.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, computed_field


# --------------------------------------------------------------------------- #
# Input
# --------------------------------------------------------------------------- #
class ProductInput(BaseModel):
    """The product/feature idea the crew analyzes (validated at the UI/CLI boundary)."""

    name: str = Field(..., description="Product or feature name.")
    description: str = Field(..., description="One-line description of the product or feature.")
    target_market: str = Field("", description="Target market or persona, if known.")


# --------------------------------------------------------------------------- #
# Competitive intelligence   (Task 2 -> output_pydantic=CompetitorMatrix)
# --------------------------------------------------------------------------- #
class Competitor(BaseModel):
    """A single competing product/company."""

    name: str = Field(..., description="Competitor company or product name.")
    positioning: str = Field("", description="How this competitor positions itself, in one sentence.")
    key_features: list[str] = Field(default_factory=list, description="Notable features they offer.")
    pricing: str = Field("", description="Short pricing summary, e.g. 'Free tier; Pro $12/user/mo'.")
    strengths: list[str] = Field(default_factory=list, description="What this competitor does well.")
    weaknesses: list[str] = Field(default_factory=list, description="Where this competitor is weak.")


class SWOT(BaseModel):
    """SWOT analysis for OUR product given the competitive landscape."""

    strengths: list[str] = Field(default_factory=list, description="Our internal strengths.")
    weaknesses: list[str] = Field(default_factory=list, description="Our internal weaknesses.")
    opportunities: list[str] = Field(default_factory=list, description="External opportunities to exploit.")
    threats: list[str] = Field(default_factory=list, description="External threats to defend against.")


class CompetitorMatrix(BaseModel):
    """Structured output of the Competitive Intelligence Analyst (Task 2)."""

    competitors: list[Competitor] = Field(
        default_factory=list, description="Three to six main competitors with features, pricing, strengths."
    )
    swot: SWOT = Field(default_factory=SWOT, description="SWOT for our product vs. the landscape.")
    summary: str = Field("", description="Two to three sentence takeaway on competitive positioning.")


# --------------------------------------------------------------------------- #
# Voice of Customer   (Task 3 -> output_pydantic=VoCInsights)
# --------------------------------------------------------------------------- #
class VoCTheme(BaseModel):
    """A recurring theme / pain point found in customer reviews."""

    theme: str = Field(..., description="Short name of the recurring theme or pain point.")
    sentiment: Literal["positive", "negative", "mixed"] = Field(
        ..., description="Overall sentiment for this theme."
    )
    frequency: int = Field(0, ge=0, description="Approximate number of reviews mentioning this theme.")
    example_quote: str = Field("", description="One representative verbatim quote from a review.")
    recommendation: str = Field("", description="What the team should do about it.")


class VoCInsights(BaseModel):
    """Structured output of the Voice-of-Customer Analyst (Task 3).

    If no reviews were provided, set ``total_reviews=0``, ``overall_sentiment='unknown'``,
    leave ``themes`` empty, and explain in ``summary``.
    """

    total_reviews: int = Field(0, ge=0, description="Number of reviews analyzed (0 if none provided).")
    overall_sentiment: Literal["positive", "negative", "mixed", "unknown"] = Field(
        "unknown", description="Overall sentiment across all analyzed reviews."
    )
    average_rating: float | None = Field(
        None, ge=0, le=5,
        description="Average star rating (0-5) if a rating column was available, otherwise null.",
    )
    themes: list[VoCTheme] = Field(default_factory=list, description="Top recurring themes / pain points.")
    top_pain_points: list[str] = Field(
        default_factory=list, description="The most pressing problems, ranked most important first."
    )
    summary: str = Field(
        "", description="Short narrative summary; state explicitly if no reviews were provided."
    )


# --------------------------------------------------------------------------- #
# Product backlog   (Task 5 -> output_pydantic=Backlog)
# --------------------------------------------------------------------------- #
class UserStory(BaseModel):
    """An Agile user story prioritized with MoSCoW and RICE."""

    title: str = Field(..., description="Short, descriptive story title.")
    user_story: str = Field(..., description="'As a <role>, I want <goal>, so that <benefit>.'")
    acceptance_criteria: list[str] = Field(
        default_factory=list, description="Given/When/Then style acceptance criteria."
    )
    moscow: Literal["Must", "Should", "Could", "Won't"] = Field(..., description="MoSCoW priority.")

    # --- RICE inputs (the LLM provides these; rice_score is derived) ---
    reach: int = Field(0, ge=0, description="RICE reach: number of users affected per time period.")
    impact: float = Field(1.0, ge=0, description="RICE impact factor (e.g. 0.25, 0.5, 1, 2, 3).")
    confidence: float = Field(0.8, ge=0, le=1, description="RICE confidence in the estimates, 0-1.")
    effort: float = Field(1.0, gt=0, description="RICE effort in person-weeks (must be greater than 0).")

    @computed_field  # type: ignore[prop-decorator]
    @property
    def rice_score(self) -> float:
        """RICE score = (reach * impact * confidence) / effort, rounded to one decimal."""
        return round((self.reach * self.impact * self.confidence) / self.effort, 1)


class Backlog(BaseModel):
    """Structured output of the Product Backlog Specialist (Task 5)."""

    items: list[UserStory] = Field(
        default_factory=list, description="Prioritized user stories (highest RICE / Must-have first)."
    )
    notes: str = Field("", description="Prioritization rationale and sequencing notes.")


# --------------------------------------------------------------------------- #
# Red-team critique   (Task 7 -> output_pydantic=CritiqueReport)
# --------------------------------------------------------------------------- #
class CritiqueReport(BaseModel):
    """Structured output of the Critic / Red-Team Reviewer (Task 7) - the differentiator."""

    risky_assumptions: list[str] = Field(
        default_factory=list, description="The riskiest unproven assumptions behind the analysis."
    )
    weak_requirements: list[str] = Field(
        default_factory=list, description="BRD requirements that are vague, untestable, or unjustified."
    )
    top_backlog_risk: str = Field(
        "", description="Why the single highest-priority backlog item might fail."
    )
    confidence: float = Field(
        ..., ge=0, le=1, description="Overall confidence in the plan: 0 (very weak) to 1 (very strong)."
    )
    verdict: str = Field(..., description="One-line go / no-go style verdict.")


# --------------------------------------------------------------------------- #
# Flow state
# --------------------------------------------------------------------------- #
class DiscoveryState(BaseModel):
    """Shared state carried through ProductDiscoveryFlow.

    Every field defaults so the Flow can instantiate an empty state and populate
    it as steps complete (parallel research first, then the sequential synthesis).
    """

    # --- inputs ---
    product_name: str = ""
    product_description: str = ""
    target_market: str = ""
    reviews_csv_path: str = ""

    # --- research outputs (parallel branches) ---
    market_brief: str = ""                              # Task 1 (Markdown)
    competitor_matrix: CompetitorMatrix | None = None   # Task 2
    voc_insights: VoCInsights | None = None             # Task 3

    # --- synthesis outputs (sequential chain) ---
    brd_markdown: str = ""                              # Task 4 (Markdown)
    backlog: Backlog | None = None                      # Task 5
    report_markdown: str = ""                           # Task 6 (Markdown)
    critique: CritiqueReport | None = None              # Task 7

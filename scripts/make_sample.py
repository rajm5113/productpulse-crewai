"""Generate a representative ProductPulse report and save it as the committed demo sample.

This builds a realistic DiscoveryState for the fictional product "TaskFlow" and exports it
to outputs/samples/taskflow/ (report.md/.html/.json/.pdf). The app's "Run example" mode and
the README sample both use report.json - so the app is fully demoable with NO API calls.

It is a *representative* sample (hand-authored to match the crew's output schema), and can be
regenerated from a real crew run once a higher-limit LLM key is available:
    .venv\\Scripts\\python.exe -m src.product_discovery.main --name TaskFlow ... --outdir outputs/samples

Run:
    .venv\\Scripts\\python.exe scripts\\make_sample.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.product_discovery.models import (  # noqa: E402
    Backlog,
    CompetitorMatrix,
    Competitor,
    CritiqueReport,
    DiscoveryState,
    SWOT,
    UserStory,
    VoCInsights,
    VoCTheme,
)
from utils.report_export import export_report  # noqa: E402

MARKET_BRIEF = """\
## Market Opportunity
The global project-management software market is estimated at roughly $6-7B in 2025 and is growing
at an estimated ~13% CAGR. The small-team segment (5-20 people) is underserved: incumbents skew either
too simple (no reporting, weak workflow) or too heavy (steep setup, enterprise pricing). TaskFlow's
wedge is a fast, opinionated tool that small software teams can adopt in minutes.

## Key Trends
- AI-assisted planning (auto-summaries, smart prioritization) is becoming table stakes.
- Mobile-first and offline expectations are rising; parity gaps are punished in reviews.
- Buyers increasingly consolidate onto one tool, valuing integrations over breadth of features.

## Target Segments
- Small software teams (5-20) running Agile sprints.
- Digital agencies juggling many short client projects.
- Early-stage startups that have outgrown spreadsheets but cannot absorb Jira's overhead.
"""

BRD = """\
## Problem Statement
Small teams find existing PM tools either too limited (no useful reporting, slow at scale) or too
complex and expensive. TaskFlow must stay simple to adopt while remaining reliable as boards grow.

## Objectives
- Deliver smooth performance on large boards (500+ cards).
- Reach feature parity between web and mobile (esp. Android).
- Provide transparent, predictable pricing for small teams with part-time contributors.

## Scope
**In:** boards/cards, sprint planning, basic reporting/dashboards, Slack + Google Calendar integrations,
guided onboarding, notification controls.
**Out (v1):** advanced portfolio management, custom enterprise SSO, a public API marketplace.

## Functional Requirements
- FR1: Boards with 500+ cards scroll and save without perceptible lag.
- FR2: The Android app supports all core web actions (attachments, comments, board edits).
- FR3: A reporting view produces sprint burndown and an exportable status summary.
- FR4: Per-workspace pricing with clear contributor limits shown before checkout.
- FR5: A guided onboarding tour for first-time users.

## Non-Functional Requirements
- NFR1: P95 board interaction latency < 200 ms at 500 cards.
- NFR2: 99.9% monthly availability; no data loss on sync conflicts (recoverable history).
- NFR3: WCAG 2.1 AA accessibility for core flows.

## Assumptions
- Most target teams are <= 20 people and price-sensitive.
- Web is the primary surface; mobile is companion but must not feel second-class.
"""

REPORT = """\
## Executive Summary
TaskFlow targets a real, underserved gap: small software teams that find Trello too thin and Jira/Asana
too heavy. Market tailwinds (AI assistance, mobile-first, tool consolidation) are favorable, and customer
feedback points to three concrete, addressable weaknesses in the category - performance at scale, Android
parity, and pricing transparency. The recommendation is to sequence the roadmap around those pain points:
ship large-board performance first (the most-cited frustration and a credible differentiator), then close
the Android gap, then make pricing predictable. Reporting/dashboards are the main feature gap versus Jira
and should follow. Executed in this order, TaskFlow can win on "fast and simple, but it scales."
"""


def build_state() -> DiscoveryState:
    return DiscoveryState(
        product_name="TaskFlow",
        product_description="a project-management app for small teams",
        target_market="small software teams",
        reviews_csv_path="data/sample_reviews.csv",
        market_brief=MARKET_BRIEF,
        competitor_matrix=CompetitorMatrix(
            competitors=[
                Competitor(name="Trello", positioning="Simple visual kanban for everyone",
                           key_features=["Boards/cards", "Power-Ups", "Automations (Butler)"],
                           pricing="Free; Standard ~$5/user/mo",
                           strengths=["Dead simple", "Fast to adopt"],
                           weaknesses=["Weak reporting", "Struggles on large boards"]),
                Competitor(name="Asana", positioning="Flexible work management for teams",
                           key_features=["Tasks/projects", "Timeline", "Rules"],
                           pricing="Premium ~$10.99/user/mo",
                           strengths=["Powerful", "Good integrations"],
                           weaknesses=["Complex for small teams", "Pricey at scale"]),
                Competitor(name="Jira", positioning="Issue tracking for software teams",
                           key_features=["Scrum/Kanban boards", "Roadmaps", "Deep Agile reporting"],
                           pricing="Standard ~$7.75/user/mo",
                           strengths=["Strong reporting", "Dev-centric"],
                           weaknesses=["Steep learning curve", "Overkill for non-devs"]),
                Competitor(name="Monday.com", positioning="Colorful, flexible work OS",
                           key_features=["Custom boards", "Dashboards", "Automations"],
                           pricing="Standard ~$9/seat/mo",
                           strengths=["Flexible", "Polished UI"],
                           weaknesses=["Gets expensive", "Can feel over-configurable"]),
            ],
            swot=SWOT(
                strengths=["Fast on web", "Minutes-to-adopt onboarding", "Opinionated, simple workflow"],
                weaknesses=["Thin reporting today", "Android lags web", "Performance dips on big boards"],
                opportunities=["AI-assisted planning", "Underserved 5-20 person segment", "Tool consolidation"],
                threats=["Trello/Asana moving down-market", "Free incumbents", "Switching inertia"],
            ),
            summary=("TaskFlow sits between Trello (too simple) and Jira/Asana (too heavy). The opening is a "
                     "fast, simple tool that still scales and reports - if performance and mobile parity are fixed."),
        ),
        voc_insights=VoCInsights(
            total_reviews=32, overall_sentiment="mixed", average_rating=3.25,
            themes=[
                VoCTheme(theme="Performance on large boards", sentiment="negative", frequency=3,
                         example_quote="Performance degrades badly on large boards (500+ cards).",
                         recommendation="Virtualize rendering; optimize save path."),
                VoCTheme(theme="Android / mobile parity", sentiment="negative", frequency=3,
                         example_quote="The Android app and web feel like two different products.",
                         recommendation="Close the mobile feature gap; fix attachment crashes."),
                VoCTheme(theme="Per-seat pricing & renewals", sentiment="negative", frequency=3,
                         example_quote="Pricing jumped at renewal with little notice.",
                         recommendation="Transparent pricing; clear contributor limits."),
                VoCTheme(theme="Ease of adoption / onboarding", sentiment="positive", frequency=5,
                         example_quote="Onboarding a client takes minutes, and they get it immediately.",
                         recommendation="Keep the fast onboarding; add a guided tour for new hires."),
                VoCTheme(theme="Support & billing responsiveness", sentiment="negative", frequency=3,
                         example_quote="Support took five days to answer a billing question.",
                         recommendation="Tighten support SLAs; self-serve billing fixes."),
            ],
            top_pain_points=[
                "Slow/laggy on large boards (500+ cards)",
                "Android app missing features and crashing on attachments",
                "Surprise per-seat pricing at renewal",
                "Weak reporting/dashboards vs. Jira",
                "Slow support on billing issues",
            ],
            summary=("Sentiment is mixed (avg 3.25/5). Customers love how fast and easy TaskFlow is to adopt, "
                     "but performance at scale, Android parity, and pricing transparency are the recurring drags."),
        ),
        brd_markdown=BRD,
        backlog=Backlog(
            items=[
                UserStory(title="Fast large boards", moscow="Must",
                          user_story="As a team lead, I want boards to stay fast at 500+ cards, so that daily use is smooth.",
                          acceptance_criteria=["Given a 500-card board, scrolling stays < 16ms/frame",
                                               "Saving a card edit completes in < 300ms at P95"],
                          reach=2000, impact=3, confidence=0.8, effort=5),
                UserStory(title="Android feature parity", moscow="Must",
                          user_story="As a mobile user, I want the Android app to match web, so that I can work on the go.",
                          acceptance_criteria=["All core web actions available on Android",
                                               "Attachment upload no longer crashes"],
                          reach=1500, impact=2, confidence=0.7, effort=6),
                UserStory(title="Transparent pricing", moscow="Should",
                          user_story="As a buyer, I want clear per-contributor pricing, so that renewals hold no surprises.",
                          acceptance_criteria=["Contributor limits shown before checkout",
                                               "Renewal price change notified 30 days ahead"],
                          reach=1200, impact=2, confidence=0.9, effort=2),
                UserStory(title="Sprint reporting & dashboards", moscow="Should",
                          user_story="As a lead, I want burndown + a status export, so that I can update stakeholders.",
                          acceptance_criteria=["Burndown chart per sprint",
                                               "One-click exportable status summary"],
                          reach=1000, impact=2, confidence=0.7, effort=4),
                UserStory(title="Guided onboarding tour", moscow="Could",
                          user_story="As a new hire, I want a guided tour, so that I am productive on day one.",
                          acceptance_criteria=["Interactive tour on first login",
                                               "Dismissible and resumable"],
                          reach=900, impact=1, confidence=0.8, effort=2),
                UserStory(title="Smart notification controls", moscow="Could",
                          user_story="As a user, I want granular notifications, so that I am not overwhelmed.",
                          acceptance_criteria=["Per-board notification settings",
                                               "Digest mode for low-priority updates"],
                          reach=800, impact=1, confidence=0.8, effort=2),
            ],
            notes="Sequence performance first (highest RICE + most-cited pain), then Android parity, then pricing.",
        ),
        report_markdown=REPORT,
        critique=CritiqueReport(
            risky_assumptions=[
                "Market sizing/CAGR are category-level estimates, not validated for the 5-20 person niche.",
                "Assumes small teams will pay for a tool positioned between free Trello and heavy Jira.",
                "Assumes performance is a true differentiator rather than table stakes competitors will match.",
            ],
            weak_requirements=[
                "FR1 'without perceptible lag' is subjective - NFR1 quantifies it, but FR1 should reference it.",
                "FR3 reporting scope is vague (which charts/exports are MVP?).",
            ],
            top_backlog_risk=("'Fast large boards' (the #1 item) may require a rendering/architecture rewrite, "
                              "making the 5-week effort optimistic; underestimating it would delay the whole roadmap."),
            confidence=0.58,
            verdict="Promising wedge, but validate the niche's willingness-to-pay and de-risk the performance rewrite before committing.",
        ),
    )


def main() -> int:
    state = build_state()
    paths = export_report(state, outdir="outputs/samples", make_pdf=True)
    # export_report writes into outputs/samples/<timestamp>_taskflow/; the app expects a stable path,
    # so also write the canonical copies under outputs/samples/taskflow/.
    import shutil
    from pathlib import Path

    src_dir = Path(paths["markdown"]).parent
    dest = Path("outputs/samples/taskflow")
    dest.mkdir(parents=True, exist_ok=True)
    for name in ("report.md", "report.html", "report.json"):
        shutil.copy(src_dir / name, dest / name)
    if "pdf" in paths:
        shutil.copy(src_dir / "report.pdf", dest / "report.pdf")
    shutil.rmtree(src_dir, ignore_errors=True)
    print("Sample written to:", dest.resolve())
    for f in sorted(dest.iterdir()):
        print("  -", f.name, f"({f.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

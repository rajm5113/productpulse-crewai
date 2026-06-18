"""CrewAI agents, tasks, and crews for ProductPulse.

The hybrid Flow (see flow.py) uses these builders:
  - three single-agent *research* crews that run in parallel, and
  - one sequential *synthesis* crew (BA -> Backlog -> Report -> Critic).

Agent and task definitions live in config/agents.yaml and config/tasks.yaml.
"""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from crewai import Agent, Crew, Process, Task

from .llm import get_analyst_llm, get_writer_llm
from .models import Backlog, CompetitorMatrix, CritiqueReport, VoCInsights
from .tools.csv_feedback_tool import CSVFeedbackTool

_CONFIG_DIR = Path(__file__).parent / "config"
DEFAULT_MAX_RPM = int(os.getenv("CREW_MAX_RPM", "10"))  # pace calls under free-tier per-minute caps (no quality impact)


def _load_yaml(name: str) -> dict:
    with (_CONFIG_DIR / name).open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


_AGENTS = _load_yaml("agents.yaml")
_TASKS = _load_yaml("tasks.yaml")


def web_search_tool():
    """Return a Serper web-search tool if SERPER_API_KEY is set, else None.

    Keeps web search optional: without a key the research agents reason from model
    knowledge instead of crashing on a missing tool credential.
    """
    if os.getenv("SERPER_API_KEY", "").strip():
        from crewai_tools import SerperDevTool  # imported lazily (needs the key)

        return SerperDevTool()
    return None


def _agent(key: str, llm, tools=None) -> Agent:
    cfg = _AGENTS[key]
    return Agent(
        role=cfg["role"].strip(),
        goal=cfg["goal"].strip(),
        backstory=cfg["backstory"].strip(),
        llm=llm,
        tools=tools or [],
        allow_delegation=False,
        verbose=False,
    )


def _task(key: str, agent: Agent, output_pydantic=None, context=None) -> Task:
    cfg = _TASKS[key]
    return Task(
        description=cfg["description"].strip(),
        expected_output=cfg["expected_output"].strip(),
        agent=agent,
        output_pydantic=output_pydantic,
        context=context or [],
    )


# --------------------------------------------------------------------------- #
# Research crews (one agent each) - parallel fan-out branches in the Flow.
# All analysts use the 70b model for quality. Web search only (no page scraping):
# full-page dumps are noisy and add little signal over Serper snippets.
# --------------------------------------------------------------------------- #
def market_research_crew() -> Crew:
    tools = [t for t in [web_search_tool()] if t]
    agent = _agent("market_research_analyst", get_analyst_llm(), tools)
    task = _task("market_research_task", agent)
    return Crew(agents=[agent], tasks=[task], process=Process.sequential, max_rpm=DEFAULT_MAX_RPM, verbose=False)


def competitive_intel_crew() -> Crew:
    tools = [t for t in [web_search_tool()] if t]
    agent = _agent("competitive_intel_analyst", get_analyst_llm(), tools)
    task = _task("competitor_task", agent, output_pydantic=CompetitorMatrix)
    return Crew(agents=[agent], tasks=[task], process=Process.sequential, max_rpm=DEFAULT_MAX_RPM, verbose=False)


def voice_of_customer_crew() -> Crew:
    agent = _agent("voc_analyst", get_analyst_llm(), [CSVFeedbackTool()])
    task = _task("voc_task", agent, output_pydantic=VoCInsights)
    return Crew(agents=[agent], tasks=[task], process=Process.sequential, max_rpm=DEFAULT_MAX_RPM, verbose=False)


# --------------------------------------------------------------------------- #
# Synthesis crew (sequential: BA -> Backlog -> Report -> Critic)
# --------------------------------------------------------------------------- #
def synthesis_crew(max_rpm: int = DEFAULT_MAX_RPM) -> Crew:
    analyst = get_analyst_llm()
    writer = get_writer_llm()

    # 70b for the analytical agents (BA, Backlog, Critic); 8b only for the report writer.
    ba = _agent("requirements_analyst", analyst)
    backlog_agent = _agent("backlog_specialist", analyst)
    report_agent = _agent("report_writer", writer)
    critic = _agent("critic", analyst)

    brd = _task("brd_task", ba)
    backlog = _task("backlog_task", backlog_agent, output_pydantic=Backlog, context=[brd])
    report = _task("report_task", report_agent, context=[brd, backlog])
    critique = _task("critique_task", critic, output_pydantic=CritiqueReport, context=[brd, backlog, report])

    return Crew(
        agents=[ba, backlog_agent, report_agent, critic],
        tasks=[brd, backlog, report, critique],
        process=Process.sequential,
        max_rpm=max_rpm,
        verbose=False,
    )

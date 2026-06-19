# ProductPulse — AI Business Analyst Crew

**Turn a product idea (plus optional real customer reviews) into a complete Business Analyst deliverable:
market research, a competitor teardown, Voice-of-Customer analysis, a Business Requirements Document, a
prioritized user-story backlog, and a _red-team critique with a confidence score_ — produced by a 7-agent
hybrid [CrewAI](https://www.crewai.com/) Flow and served through a Streamlit app.**

> **▶️ Live demo:** _add your Streamlit Cloud URL here after deploying_ (`…/?demo=1`) — the demo needs **no API key**. Deploy guide: [docs/DEPLOY.md](docs/DEPLOY.md).

![ProductPulse UI](docs/screenshots/app_demo.png)

---

## Why this project is interesting

Most multi-agent demos are a single linear chain. ProductPulse is a **hybrid orchestration**: three
independent research agents run **in parallel**, their results are **joined**, and a **sequential** synthesis
chain turns them into a BRD, a RICE-scored backlog, and finally an **adversarial red-team review** that
scores its own confidence (0–1). It mirrors how a real product team actually works — research fans out,
then converges into a plan, which then gets stress-tested.

```mermaid
flowchart TD
    IN["Product idea + optional reviews.csv"] --> ING(("@start ingest"))
    ING -->|parallel| M["Market Research<br/>(web search)"]
    ING -->|parallel| C["Competitive Intel<br/>(web search)"]
    ING -->|parallel| V["Voice-of-Customer<br/>(CSV tool)"]
    M --> J{"and_ join"}
    C --> J
    V --> J
    J --> BA["Requirements Analyst → BRD"]
    BA --> BK["Backlog Specialist → user stories + RICE"]
    BK --> RW["Report Writer → executive summary"]
    RW --> CR["Critic / Red-Team → confidence score"]
    CR --> OUT["Report → Markdown / HTML / JSON / PDF"]
```

| Stage | Agents | Output |
|---|---|---|
| 🟢 Parallel research | Market Research · Competitive Intel · Voice-of-Customer | market brief · `CompetitorMatrix` + SWOT · `VoCInsights` |
| 🔵 Sequential synthesis | Requirements Analyst · Backlog Specialist · Report Writer · **Critic** | BRD · `Backlog` (RICE) · exec summary · **`CritiqueReport` + confidence** |

📐 **Deep dive:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — full workflow walkthrough, the per-agent **model strategy** (reasoning vs. writing tier; Gemini primary + Groq fallback), and the failover mechanism.

## Skills demonstrated

- **Multi-agent orchestration** with **CrewAI Flows** (`@start` / `@listen` / `and_`) — true parallel
  fan-out, joined into a sequential synthesis crew.
- **Structured outputs**: typed **Pydantic** models via `output_pydantic`, incl. a Pydantic
  `@computed_field` for RICE scoring (the LLM never does the arithmetic).
- **Tool integration**: web search (Serper), and a custom `BaseTool` that turns a reviews CSV into a
  compact, token-safe digest (auto-detects columns, samples the lowest/highest-rated reviews).
- **Adversarial self-review**: a red-team Critic that surfaces risky assumptions, weak requirements, and a
  calibrated confidence score — the project's differentiator.
- **Multi-provider failover & rate-limit engineering**: Gemini-primary with **automatic Groq fallback** on
  rate/quota limits (with cross-provider message sanitization); fixed a CrewAI-1.14 + Groq `cache_breakpoint`
  incompatibility; limits never silently degrade output — see [Notes](#notes--llm-backend).
- **Full-stack delivery**: Streamlit UI with tabbed results, downloadable reports (MD/HTML/JSON/PDF), and a
  no-API demo mode.

## Quickstart

> Requires **Python 3.13**. Everything runs inside a project virtual environment — nothing is installed globally.

```powershell
# 1. Create the venv and install deps
python -m venv .venv
.venv\Scripts\pip.exe install -r requirements.txt

# 2. Add your keys
Copy-Item .env.example .env      # then edit .env: GROQ_API_KEY=... (SERPER_API_KEY optional)
.venv\Scripts\python.exe scripts\check_setup.py     # expect: [PASS] Groq completion -> OK

# 3a. Run the web app
.venv\Scripts\python.exe -m streamlit run app.py
#    → open http://localhost:8501  (click "Run example" for the no-API demo)

# 3b. ...or run headless from the CLI
.venv\Scripts\python.exe -m src.product_discovery.main `
  --name "TaskFlow" --description "a project-management app for small teams" `
  --target-market "small software teams" --reviews data/sample_reviews.csv
#    → writes a report to outputs/<timestamp>_taskflow/
```

### Try it with zero setup — demo mode

Click **"Run example (cached, no API)"** in the app (or open `?demo=1`) to load a pre-generated **TaskFlow**
report instantly — no API key, no rate limits. A committed sample lives in
[`outputs/samples/taskflow/`](outputs/samples/taskflow/) (Markdown / HTML / JSON / PDF).

## Project structure

```
src/product_discovery/
  config/agents.yaml · tasks.yaml   # 7 agents + 7 tasks
  models.py                         # Pydantic: CompetitorMatrix, VoCInsights, Backlog, CritiqueReport, DiscoveryState
  tools/csv_feedback_tool.py        # custom CrewAI tool (reviews CSV → digest)
  llm.py                            # Groq via LiteLLM; rate-limit helpers
  crew.py                           # research crews + sequential synthesis crew
  flow.py                           # the hybrid CrewAI Flow
  main.py                           # CLI entrypoint
utils/report_export.py              # assemble + export md/html/json/pdf
app.py                              # Streamlit UI
scripts/                            # check_setup.py · make_sample.py · screenshot_app.py
data/sample_reviews.csv             # demo dataset
```

## Notes — LLM backend

**Gemini primary, Groq automatic fallback.** Each agent LLM uses Google **`gemini-2.5-flash`** (high free
limits); if Gemini returns a rate/quota error, the call transparently retries on **Groq**
(`llama-3.3-70b-versatile`) — so the pipeline runs smoothly without hard failures and **never silently
degrades output quality**. If only one provider key is set, that provider is used. All of it is configurable
in `.env`: `ANALYST_MODEL` / `WRITER_MODEL` and `ANALYST_FALLBACK_MODEL` / `WRITER_FALLBACK_MODEL`. Free keys:
Gemini at [aistudio.google.com/apikey](https://aistudio.google.com/apikey), Groq at
[console.groq.com](https://console.groq.com).

---

*Built as a portfolio project to demonstrate production-style multi-agent engineering with CrewAI.*

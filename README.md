# ProductPulse — AI Business Analyst Crew

**Turn a product idea (plus optional real customer reviews) into a complete Business Analyst deliverable —
market research, a competitor teardown, Voice-of-Customer analysis, a Business Requirements Document, a
RICE-prioritized backlog, and a _red-team critique with a confidence score_ — produced by a 7-agent hybrid
[CrewAI](https://www.crewai.com/) Flow and served through a Streamlit app.**

[![Live Demo](https://img.shields.io/badge/▶_Live_Demo-Streamlit_Cloud-FF4B4B?logo=streamlit&logoColor=white)](https://appuctpulse-crewai-umxkaweva8xc924ng98pbb.streamlit.app/?demo=1)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![CrewAI](https://img.shields.io/badge/CrewAI-1.14-FF5A50)](https://www.crewai.com/)
[![LLMs](https://img.shields.io/badge/LLMs-Gemini_+_Groq-4285F4)](#-model-strategy-deliberate-per-agent)
[![UI](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)

> ### ▶️ **[Try the live demo](https://appuctpulse-crewai-umxkaweva8xc924ng98pbb.streamlit.app/?demo=1)** — click **"Run example"**, no sign-up, no API key.

![ProductPulse UI](docs/screenshots/app_demo.png)

---

## 🧠 What it does

You give it a product idea (and optionally upload a customer-reviews CSV). A crew of **7 specialized AI
agents** then does what a real product team does — research fans out, converges into a plan, and the plan
gets stress-tested:

```mermaid
flowchart TD
    IN["Product idea + optional reviews.csv"] --> ING(("@start ingest"))
    ING -->|parallel| M["1 · Market Research<br/>(web search)"]
    ING -->|parallel| C["2 · Competitive Intel<br/>(web search)"]
    ING -->|parallel| V["3 · Voice-of-Customer<br/>(CSV tool)"]
    M --> J{"and_ join"}
    C --> J
    V --> J
    J --> BA["4 · Requirements Analyst → BRD"]
    BA --> BK["5 · Backlog Specialist → user stories + RICE"]
    BK --> RW["6 · Report Writer → executive summary"]
    RW --> CR["7 · Critic / Red-Team → confidence score"]
    CR --> OUT["Report → Markdown / HTML / JSON / PDF"]
```

| Stage | Agents | Output |
|---|---|---|
| 🟢 **Parallel research** | Market Research · Competitive Intel · Voice-of-Customer | market brief · `CompetitorMatrix` + SWOT · `VoCInsights` |
| 🔵 **Sequential synthesis** | Requirements Analyst · Backlog Specialist · Report Writer · **Critic** | BRD · `Backlog` (RICE) · exec summary · **`CritiqueReport` + confidence** |

## 📄 What it actually produced (real run, not a mockup)

For a sample product **"TaskFlow"** (+ 32 real reviews), the crew generated:
- A **market brief** with sizing/trends (web-search-grounded).
- **6 real competitors** — Asana, Trello, ClickUp, Monday.com, Notion, Basecamp — with a SWOT.
- **Voice-of-Customer** over 32 reviews → "mixed" sentiment; the backlog's **#1 item became "Mobile App
  Stability & Feature Parity"**, synthesized directly from the Android pain points in the data.
- A **BRD**, a **7-item RICE-scored backlog**, and a **red-team critique at 0.55 confidence**:
  *"Directionally sound, but critical technical and market assumptions are unvalidated, and key requirements
  are untestable."*

The full report (Markdown / HTML / JSON / PDF) is committed at
[`outputs/samples/taskflow/`](outputs/samples/taskflow/) and powers the no-API demo.

## 🎯 Model strategy — deliberate, per-agent

Models are routed **by cognitive load**, and the same split is **mirrored across two providers** (Gemini
primary with automatic Groq fallback):

| Tier | Used by | Primary (Gemini) | Fallback (Groq) | Why |
|---|---|---|---|---|
| 🧠 **Reasoning** | Market/Competitor/VoC research, **BA**, Backlog, **Critic** | `gemini-2.5-flash` | `llama-3.3-70b-versatile` | analyze · compare · synthesize · self-critique |
| ✍️ **Writing** | Report Writer | `gemini-2.5-flash-lite` | `llama-3.1-8b-instant` | only *assembles* what's already reasoned → lighter & faster, no quality loss |

📐 **Full deep-dive:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — workflow walkthrough, per-agent model
table + rationale, and the failover mechanism (with interview talking points).

## 🛠️ Engineering highlights (real problems solved)

- **Hybrid orchestration with CrewAI Flows** (`@start` / `@listen` / `and_`) — parallel fan-out joined into a
  sequential synthesis crew, capped by an **adversarial red-team Critic** that scores its own confidence.
- **Multi-provider failover** — Gemini → Groq on rate limits, quota exhaustion, **or transient 503 overloads**,
  with **cross-provider message sanitization** so a Gemini→Groq handoff mid-tool-use doesn't break on
  provider-specific message objects.
- **Provider-quirk debugging** — diagnosed and fixed a **CrewAI 1.14 + Groq `cache_breakpoint`** incompatibility
  that crashed every Groq call.
- **Diagnose-first rate-limit engineering** — a cheap pre-run probe revealed the true constraint (a **daily**
  Gemini request cap, not a per-minute one); the pipeline **fails gracefully with guidance and never silently
  degrades output** when a limit is hit.
- **Structured outputs** — typed **Pydantic** models via `output_pydantic`; `rice_score` is a Pydantic
  **computed field** (the LLM supplies the inputs, the math is derived — no model arithmetic).
- **Custom tool** — a `BaseTool` that turns an arbitrary reviews CSV into a compact, token-safe digest
  (auto-detects columns, samples the lowest/highest-rated reviews for maximum signal).
- **Deploy-robust UI** — the demo path doesn't import the heavy CrewAI stack at startup, so the public app
  is fast and memory-safe; reports export to **Markdown / HTML / JSON / PDF**.

## 💼 Skills demonstrated

`Multi-agent orchestration` · `CrewAI Flows` · `LLM application engineering` · `Structured outputs (Pydantic)`
· `Tool integration & RAG-style data ingestion` · `Adversarial self-review / red-teaming` · `Multi-provider
failover` · `Rate-limit & quota engineering` · `Prompt & role design` · `Full-stack delivery (Streamlit)` ·
`Cloud deployment` · `Business analysis (BRD, RICE/MoSCoW, SWOT, Voice-of-Customer)`

## 🚀 Quickstart (run locally)

> Requires **Python 3.13** (CrewAI needs `<3.14`). Everything runs inside a project virtualenv.

```powershell
# 1. Create the venv and install deps
python -m venv .venv
.venv\Scripts\pip.exe install -r requirements.txt

# 2. Add your keys (both free)
Copy-Item .env.example .env
#   edit .env:  GEMINI_API_KEY=...  (primary)   GROQ_API_KEY=...  (fallback)   SERPER_API_KEY=...  (web search, optional)
.venv\Scripts\python.exe scripts\check_setup.py     # expect: [PASS] LLM completion (...) -> OK

# 3a. Run the web app
.venv\Scripts\python.exe -m streamlit run app.py     # http://localhost:8501

# 3b. ...or run headless from the CLI
.venv\Scripts\python.exe -m src.product_discovery.main `
  --name "TaskFlow" --description "a project-management app for small teams" `
  --target-market "small software teams" --reviews data/sample_reviews.csv
```

**Free-tier tip:** a fast multi-agent run can exceed free per-minute limits. For a smooth free run, pace it:
```powershell
$env:PRODUCTPULSE_PACE_SECONDS='22'; $env:CREW_MAX_RPM='5'; .venv\Scripts\python.exe -m src.product_discovery.main --name "TaskFlow" --description "..."
```

### Zero-setup demo
Click **"Run example (cached, no API)"** in the app (or open `…/?demo=1`) — the full pre-generated report
renders instantly, no key, no rate limits.

## 📂 Project structure

```
src/product_discovery/
  config/agents.yaml · tasks.yaml   # 7 agents + 7 tasks
  models.py                         # Pydantic: CompetitorMatrix, VoCInsights, Backlog, CritiqueReport, DiscoveryState
  tools/csv_feedback_tool.py        # custom CrewAI tool (reviews CSV → digest)
  llm.py                            # model strategy + Gemini-primary/Groq-fallback failover
  crew.py                           # research crews + sequential synthesis crew (model wiring)
  flow.py                           # the hybrid CrewAI Flow
  main.py                           # CLI entrypoint
utils/report_export.py              # assemble + export md/html/json/pdf
app.py                              # Streamlit UI (tabbed results, downloads, demo mode)
scripts/                            # check_setup.py · make_sample.py · screenshot_app.py
data/sample_reviews.csv             # demo dataset
docs/                               # ARCHITECTURE.md · DEPLOY.md · screenshots
outputs/samples/taskflow/           # committed real sample report (md/html/json/pdf)
```

## 🧰 Tech stack

**CrewAI 1.14** (Flows + crews) · **LiteLLM** + **google-genai** (Gemini) · **Groq** (Llama 3.x) ·
**Pydantic v2** · **Streamlit** · **pandas** · **Serper** (web search) · **xhtml2pdf** · **Python 3.13**.

## 📚 Docs & further reading

- 📐 **[Architecture & model strategy](docs/ARCHITECTURE.md)** — the deep technical reference.
- 🚀 **[Deploy guide](docs/DEPLOY.md)** — Streamlit Community Cloud, secrets, troubleshooting.
- 🗂️ **[Project plan](PROJECT_PLAN.md)** + **[specs/](specs/)** — the full phase-by-phase build (spec-driven, with reviews).

---

*Built as a portfolio project to demonstrate production-style, multi-provider, multi-agent LLM engineering
with CrewAI — from orchestration design through deployment.*

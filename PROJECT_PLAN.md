# ProductPulse — AI Business Analyst Crew (CrewAI)

**A multi-agent "Product Discovery Suite" that turns a product idea (+ optional real customer-feedback CSV) into a complete Business Analyst deliverable** — market research, competitor teardown, Voice-of-Customer analysis, a Business Requirements Document (BRD), and a prioritized user-story backlog, and a red-team critique with a confidence score — delivered through a Streamlit web app with downloadable reports.

> 📄 **This document is `PROJECT_PLAN.md` inside your working folder** `C:\Movie\Project_B.A(CrewAI)\`. Everything in this project — code, configs, data, the app, outputs — is created inside that one root folder. Read it, change anything, and we adjust before a single line of code is written.

> ✋ **Working agreement:** This plan is saved; now I **stop and wait for your nod**. From here we go **one phase at a time** — I build a phase, show you the result, and wait for your "next" before moving on. You stay in control the whole way.

---

## 1. Context — why this project

You just finished the DeepLearning.AI / Coursera CrewAI course and want **one sophisticated, industry-relevant portfolio project** that proves to recruiters you can build real multi-agent systems — to land a Business Analyst / Product internship or junior role.

Decisions already locked in:

| Decision | Choice |
|---|---|
| **Domain** | Product / SaaS / Tech Business Analyst (highest entry-level demand) |
| **Scope** | Full app — crew + UI + real data (the version that actually impresses) |
| **LLM backend** | Groq free API (`groq/llama-3.3-70b-versatile`) |
| **Python comfort** | Intermediate (real code + clear explanations) |
| **Flagship concept** | Combined "Product Discovery Suite" |

Environment confirmed: empty greenfield folder, **Python 3.13.5**, pip 25.2. **CrewAI 1.14.7 supports Python 3.13** (`requires_python <3.14,>=3.10`) — no Python downgrade needed. **Flows API verified** against the docs: `from crewai.flow.flow import Flow, start, listen, and_` with typed `Flow[State]`, parallel `@listen(start)` branches, `and_()` join, `kickoff()` + `plot()`.

The goal isn't just working code — it's a **recruiter-facing artifact**: clean repo, README with architecture diagram, sample outputs, screenshots, and (optionally) a live Streamlit Cloud link.

---

## 2. What we're building

A Streamlit app where you enter a product/feature idea (name, one-line description, target market/persona) and optionally upload a customer-reviews CSV. A **CrewAI Flow** orchestrates 7 specialized agents in a **hybrid topology** — three independent research agents run **in parallel**, then a **sequential** synthesis chain produces a polished, multi-section BA report capped by a red-team critique with a confidence score — rendered in tabs and downloadable as Markdown / HTML / JSON.

```
INPUT  ->  product idea  +  (optional) customer_reviews.csv
              |
   ┌────────── PARALLEL (fan-out) ──────────┐
   |  Market Research   Competitive Intel   Voice-of-Customer
   |  (web search)      (web + scrape)      (CSV tool)
   └──────────────────┬─────────────────────┘
                      |  join (fan-in)
   ┌────────── SEQUENTIAL (chain) ──────────┐
   |  Requirements Analyst (BRD) -> Backlog Specialist -> Report Writer -> Critic (red-team)
   └─────────────────────────────────────────┘
              |
OUTPUT ->  Executive Summary | Market | Competitors | Voice-of-Customer | BRD | Backlog | Critique (confidence score)
```

---

## 3. What I'll need from you (both free, ~5 min, only needed to *run* it)

I can write **all** the code without these. They're only required when we actually execute the crew.

1. **Groq API key** (required) — free at **console.groq.com -> API Keys**. No credit card. Powers every agent.
2. **Serper API key** (recommended, for web search) — free 2,500 searches at **serper.dev**. No credit card. Prefer zero extra signups? Say so and I'll swap in a no-key DuckDuckGo search tool.

Both go into a `.env` file (I'll generate `.env.example` showing exactly what to paste where). Keys are never committed.

---

## 4. The crew (agents, by orchestration stage)

A **CrewAI Flow** drives the orchestration. Agents 1-3 are independent and run **in parallel**; agents 4-7 form a **sequential** synthesis chain that consumes the joined research and ends with an adversarial review. Agents/tasks are defined in `config/agents.yaml` + `config/tasks.yaml`; the Flow wires the parallel/sequential topology in `flow.py`.

| # | Agent | Stage | Tools | Produces |
|---|-------|-------|-------|----------|
| 1 | **Market Research Analyst** | 🟢 Parallel | web search | Market size, trends, target segments -> Markdown brief |
| 2 | **Competitive Intelligence Analyst** | 🟢 Parallel | web search + scrape | Competitor list, feature/pricing matrix, SWOT -> `CompetitorMatrix` (structured) |
| 3 | **Voice-of-Customer Analyst** | 🟢 Parallel | custom CSV tool | Sentiment, recurring themes, top pain points -> `VoCInsights` (structured). Skips gracefully if no CSV. |
| — | *join (fan-in): wait for 1, 2, 3* | 🔗 Barrier | — | All three research outputs collected into Flow state |
| 4 | **Requirements Analyst (BA)** | 🔵 Sequential | — (synthesizes 1-3) | BRD: problem, objectives, scope, functional + non-functional requirements -> Markdown |
| 5 | **Product Backlog Specialist** | 🔵 Sequential | — | Agile user stories + acceptance criteria, RICE/MoSCoW priority -> `Backlog` (structured) |
| 6 | **Report Writer / Editor** | 🔵 Sequential | — | Executive summary + assembles the full polished report -> Markdown |
| 7 | **Critic / Red-Team Reviewer** | 🔵 Sequential (runs last) | — (reads the assembled report) | `CritiqueReport` (structured): riskiest assumptions, weakest requirements, why the top backlog item might fail, **confidence score (0-1)**, one-line verdict |

**Structured outputs:** tasks 2 / 3 / 5 / 7 use `output_pydantic` (schemas in `models.py`) so the UI can render real tables; tasks 1 / 4 / 6 return Markdown.

---

## 5. Tech stack & key decisions

- **CrewAI 1.14.7 + crewai-tools** — **CrewAI Flows** (`@start` / `@listen` / `and_`) for hybrid orchestration: parallel research branches joined into a sequential synthesis **Crew** (`@CrewBase`, YAML agent/task config). Flow state is a typed Pydantic model carrying inputs + intermediate outputs.
- **LLM (Groq via LiteLLM):** `groq/llama-3.3-70b-versatile` for the analysis agents **and the Critic** (it needs sharp reasoning, not formatting); `groq/llama-3.1-8b-instant` for the lighter report/formatting agent (saves free-tier tokens). Per-agent model assignment.
- **Web search:** `SerperDevTool` (free 2,500 searches). Fallback: no-key DuckDuckGo custom tool.
- **Scraping:** `ScrapeWebsiteTool` (no key).
- **CSV feedback:** custom CrewAI tool using **pandas** to load + summarize uploaded reviews into a compact, token-safe digest.
- **UI:** **Streamlit** (form, CSV upload, progress, tabbed results, downloads, "Run example" demo mode).
- **Export:** Markdown + HTML (via `markdown`) baseline; PDF optional via `xhtml2pdf` (pure-Python, Windows-friendly — avoids WeasyPrint/GTK pain).
- **Config:** `python-dotenv` + `.env`.

---

## 6. Final project structure (everything inside your root folder)

```
C:\Movie\Project_B.A(CrewAI)\
├─ PROJECT_PLAN.md          # this document (created first)
├─ README.md               # recruiter-facing: pitch, diagram, screenshots, setup
├─ requirements.txt
├─ .env.example            # GROQ_API_KEY=, SERPER_API_KEY=, model names
├─ .gitignore              # .venv, .env, outputs/, __pycache__
├─ data/
│  └─ sample_reviews.csv   # demo dataset so the app runs out-of-the-box
├─ outputs/                # generated reports (samples/ committed for recruiters)
├─ app.py                  # Streamlit UI (root -> easy to run/deploy)
├─ scripts/
│  └─ check_setup.py       # Groq + Serper connectivity smoke test
├─ utils/
│  └─ report_export.py     # assemble + export md / html / json / pdf
└─ src/product_discovery/
   ├─ __init__.py
   ├─ models.py            # Pydantic: CompetitorMatrix, VoCInsights, Backlog, CritiqueReport (+ Flow state)
   ├─ crew.py              # @CrewBase: agents, tasks; builds research agents + sequential synthesis crew
   ├─ flow.py              # CrewAI Flow: parallel research -> join -> sequential synthesis
   ├─ main.py              # CLI entrypoint (kicks off the Flow)
   ├─ config/
   │  ├─ agents.yaml
   │  └─ tasks.yaml
   └─ tools/
      ├─ __init__.py
      └─ csv_feedback_tool.py
```

---

## 7. Implementation phases (each with numbered specs + done-criteria)

> We execute these **in order, one at a time, pausing for your nod between phases.** Each spec is a concrete, checkable unit of work.

### Phase 0 — Save this plan to your folder
**Goal:** the full plan lives in your working directory before any code.
- **0.1** Write this document to `C:\Movie\Project_B.A(CrewAI)\PROJECT_PLAN.md`.  ✅ (done)
- **0.2** Stop and wait for your review + nod.
**Done when:** `PROJECT_PLAN.md` exists in your root and you say "go".

### Phase 1 — Scaffold & environment
**Goal:** empty folder -> runnable, installable Python project skeleton, **all inside an isolated `.venv`** (the global Python is used only to create the venv; nothing is ever installed globally).
- **1.1** Create the project venv `.venv` (`python -m venv .venv`), then the folder tree from §6 (`src/product_discovery/{config,tools}`, `data`, `outputs`, `utils`, `scripts`) with `__init__.py` where needed. Every later spec runs with the venv Python (`.venv\Scripts\python.exe`).
- **1.2** Write `requirements.txt` with pinned deps: `crewai`, `crewai-tools`, `litellm` (enables Groq models), `streamlit`, `pandas`, `python-dotenv`, `markdown`, `xhtml2pdf`.
- **1.3** Write `.env.example` (Groq + Serper keys, model names).
- **1.4** Write `.gitignore` (`.venv`, `.env`, `outputs/`, `__pycache__`, `*.pyc`).
- **1.5** Create `data/sample_reviews.csv` — ~30-40 realistic SaaS reviews (text + rating) so the app works out-of-the-box.
- **1.6** Activate `.venv` and `pip install -r requirements.txt` **into the venv** (never global), using `.venv\Scripts\pip.exe`.
**Files:** `requirements.txt`, `.env.example`, `.gitignore`, `data/sample_reviews.csv`, package dirs.
**Done when:** install succeeds on Python 3.13 and `crewai version` prints.

### Phase 2 — Data models (structured outputs)
**Goal:** define the typed shapes the crew returns.
- **2.1** `models.py`: Pydantic models — `Competitor`, `SWOT`, `CompetitorMatrix`; `VoCTheme`, `VoCInsights`; `UserStory`, `Backlog` (with RICE fields: reach, impact, confidence, effort, score); `CritiqueReport` (`risky_assumptions: list[str]`, `weak_requirements: list[str]`, `top_backlog_risk: str`, `confidence: float`, `verdict: str`).
- **2.2** Add clear field descriptions (these steer the LLM via `output_pydantic`).
- **2.3** Self-test: instantiate each model with dummy data.
**Files:** `src/product_discovery/models.py`
**Done when:** importing the module and building sample objects validates with no errors.

### Phase 3 — Custom CSV feedback tool
**Goal:** turn an uploaded reviews CSV into a compact, token-safe digest for the VoC agent.
- **3.1** `csv_feedback_tool.py`: subclass `crewai.tools.BaseTool` with a Pydantic args schema.
- **3.2** Load CSV with pandas; auto-detect the review-text column; use a rating column if present.
- **3.3** Build a digest: review count, rating distribution, and a capped sample of representative reviews (token control).
- **3.4** Graceful handling for missing file / empty CSV / no text column.
- **3.5** Unit-test against `data/sample_reviews.csv`.
**Files:** `src/product_discovery/tools/csv_feedback_tool.py`
**Done when:** running the tool on the sample CSV prints a clean digest, no crashes.

### Phase 4 — LLM config + connectivity smoke test
**Goal:** confirm Groq actually responds before wiring the full crew.
- **4.1** Build CrewAI `LLM` objects for both models (70b for analysts, 8b-instant for writer), reading keys from `.env`.
- **4.2** `scripts/check_setup.py`: one Groq completion + confirm the Serper key is present; print a clear PASS/FAIL.
- **4.3** Document the expected output in the script header.
**Files:** `scripts/check_setup.py` (+ LLM helper, likely in `crew.py`)
**Done when:** `python scripts/check_setup.py` returns a Groq response (uses your key).

### Phase 5 — Hybrid orchestration (agents, tasks, crew, Flow, CLI)
**Goal:** the 7 agents run end-to-end via a CrewAI Flow — research in parallel, synthesis + red-team critique in sequence — from the command line.
- **5.1** `config/agents.yaml`: 7 agents (role, goal, backstory, llm, tools) per §4 — including the **Critic / Red-Team Reviewer** (70b model, no tools).
- **5.2** `config/tasks.yaml`: 7 tasks (description, expected_output, agent, `output_pydantic` where applicable) — the Critic task outputs `CritiqueReport`.
- **5.3** `crew.py`: `@CrewBase` builders — the 3 research agents (each a single-agent crew/task) and a **sequential synthesis Crew** (BA -> Backlog -> Report -> Critic) with `max_rpm` throttle; tools attached (Serper, Scrape, CSV).
- **5.4** `flow.py`: `ProductDiscoveryFlow(Flow[DiscoveryState])` — `@start` ingests inputs; three parallel `@listen(start)` research branches write into Flow state; `@listen(and_(market, competitor, voc))` runs the synthesis crew; the **Critic runs last in the chain, reading the finished report to produce the `CritiqueReport` + confidence score**.
- **5.5** `main.py`: CLI accepting product inputs (+ optional CSV path) -> `flow.kickoff(inputs=...)` -> saves raw outputs.
- **5.6** First full run on an example idea; confirm the 3 research branches execute concurrently and the synthesis-then-critique chain runs in order.
**Files:** `config/agents.yaml`, `config/tasks.yaml`, `crew.py`, `flow.py`, `main.py`
**Done when:** `python -m src.product_discovery.main` completes, research runs in parallel, and all 7 sections (incl. Critique) are produced. (Tip: `flow.plot()` renders the orchestration graph — great README material.)

### Phase 6 — Report assembly & export
**Goal:** stitch task outputs into one polished report + downloadable formats.
- **6.1** `report_export.py`: assemble Markdown in order (Exec Summary -> Market -> Competitors -> VoC -> BRD -> Backlog -> **Red-Team Critique**).
- **6.2** Render structured (Pydantic) sections into Markdown tables — including the `CritiqueReport` (assumptions / weak-requirements lists as a table, plus a prominent **confidence-score** line and verdict).
- **6.3** Export helpers: `.md`, `.html` (via `markdown`), `.json` (raw structured data); optional `.pdf` (`xhtml2pdf`).
- **6.4** Save into `outputs/<timestamp>_<product>/`.
**Files:** `utils/report_export.py`
**Done when:** a CLI run drops a complete `report.md` (+ `.html` / `.json`) in `outputs/`.

### Phase 7 — Streamlit UI
**Goal:** the recruiter-facing web app.
- **7.1** `app.py` layout: sidebar (key status, model picker, `max_rpm`); main input form (product name, description, target market, optional CSV upload).
- **7.2** Run button -> execute the crew with live progress (`st.status` / step callback); clear error + rate-limit messaging.
- **7.3** Results in tabs: Market | Competitors | VoC | BRD | Backlog | **Critique** | Full Report; render tables for the structured parts. Surface the Critic's **confidence score** prominently as a metric/badge near the top of the results (it's the eye-catching bit).
- **7.4** Download buttons: Markdown / HTML / JSON (+ PDF if enabled).
- **7.5** **"Run example" demo mode** (prefilled inputs + bundled reviews) **and** a no-API cached-result mode so a demo always works.
**Files:** `app.py`
**Done when:** `streamlit run app.py` -> example run fills all tabs and downloads work.

### Phase 8 — Recruiter polish & docs
**Goal:** make it read like a senior portfolio piece.
- **8.1** `README.md`: one-line pitch, screenshot, **Mermaid architecture diagram**, setup steps, "skills demonstrated", sample-output link.
- **8.2** Commit a generated sample report under `outputs/samples/`.
- **8.3** Capture 2-3 screenshots / a short GIF.
- **8.4** Short "How it works" architecture note.
**Files:** `README.md`, `outputs/samples/*`, `docs/screenshots/*`
**Done when:** README renders with diagram + screenshots; a fresh reader gets it in ~30 seconds.

### Phase 9 — (Optional) Deploy for a live link
**Goal:** a public URL recruiters can click.
- **9.1** Push to a public GitHub repo.
- **9.2** Deploy to Streamlit Community Cloud; keys in Streamlit **secrets**.
- **9.3** Enable demo/cached mode publicly (avoids key abuse + rate limits).
- **9.4** Add the live link/badge to the README header.
**Done when:** the public URL loads and the demo run works.

---

## 8. Groq free-tier / rate-limit handling (baked in for reliability)

Groq's free tier is rate-limited (per-minute requests + tokens, daily cap). The hybrid Flow runs only **3 research agents in parallel** (a small, bounded burst) before the sequential chain, so the design includes:
- **Bounded parallelism** — exactly 3 concurrent research branches at peak, then strictly ordered synthesis (no runaway fan-out).
- **`max_rpm`** on the synthesis crew (~25-30) to self-throttle; optional cap on concurrent research branches if a key is tight.
- **Lighter model** (`llama-3.1-8b-instant`) for the report/formatting agent.
- **Compact CSV digests + web-result reuse** to keep token counts down.
- **Demo/cached mode** in the UI — a pre-generated run with no API calls, so a demo never fails in front of a recruiter.

---

## 9. Verification (end-to-end)

- **Deps:** `pip install -r requirements.txt` succeeds on Python 3.13.5; `crewai version` works.
- **Setup:** `python scripts/check_setup.py` returns a Groq completion (validates your key).
- **CSV tool:** unit check loads `data/sample_reviews.csv` and returns a digest.
- **CLI run:** `python -m src.product_discovery.main` produces a full report in `outputs/` with all 7 sections (incl. the Red-Team Critique + confidence score).
- **UI:** `streamlit run app.py` -> "Run example" -> all tabs populate, structured tables render, downloads work.

---

## 10. Recruiter-facing polish (what makes this land interviews)

- README opens with a pitch + screenshot + Mermaid diagram of the agent pipeline.
- **Skills demonstrated:** multi-agent orchestration, **hybrid parallel/sequential Flows**, **adversarial self-review / built-in red-teaming with confidence scoring**, tool integration (search / scrape / data), structured outputs, prompt & role design, rate-limit engineering, full-stack delivery (UI + deploy).
- Committed sample output + screenshots so reviewers see value without running anything.
- Optional live Streamlit Cloud link in the README header.

---

## 11. Open considerations (decide as we go — not blocking)

- Serper free key vs. no-key DuckDuckGo tool — default to Serper; switch anytime.
- PDF export is a stretch (`xhtml2pdf`); Markdown/HTML is the guaranteed baseline.
- Public deploy (small key-abuse risk) vs. shipping a recorded demo GIF + sample outputs only.

---

## Progress tracker

- [x] Phase 0 — Save this plan to your folder
- [x] Phase 1 — Scaffold & environment
- [x] Phase 2 — Data models
- [x] Phase 3 — Custom CSV feedback tool
- [x] Phase 4 — LLM config + smoke test  (code done; live Groq call pending your `GROQ_API_KEY`)
- [x] Phase 5 — Hybrid orchestration (agents, tasks, crew, Flow, CLI) + Critic  (✅ full live run completed on Gemini primary + Groq fallback)
- [x] Phase 6 — Report assembly & export  (fully tested, incl. PDF)
- [x] Phase 7 — Streamlit UI  (demo mode + screenshot verified; live "Run analysis" needs a higher-limit LLM key)
- [x] Phase 8 — Recruiter polish & docs  (README + Mermaid diagram + screenshot + committed sample)
- [ ] Phase 9 — (Optional) Deploy

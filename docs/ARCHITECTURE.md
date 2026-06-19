# ProductPulse — Architecture & Model Strategy

A deep reference for **how the workflow runs**, **which model powers each agent**, and **why** — including the
Gemini-primary / Groq-fallback design. Written so it can be walked through in an interview.

---

## 1. The pipeline at a glance

A single **CrewAI Flow** (`src/product_discovery/flow.py`) orchestrates 7 agents in a **hybrid topology**:
three independent research agents run first (fan-out), their results are **joined**, then a **sequential**
synthesis chain turns them into a plan and finally stress-tests it.

```mermaid
flowchart TD
    IN["Product idea + (optional) reviews.csv"] --> ING(["@start ingest"])

    subgraph RESEARCH["Stage A — research (independent, fan-out)"]
        MR["1 · Market Research<br/>tool: web search<br/>reasoning tier"]
        CI["2 · Competitive Intel<br/>tool: web search<br/>reasoning tier"]
        VC["3 · Voice-of-Customer<br/>tool: CSV digest<br/>reasoning tier"]
    end

    ING --> MR & CI & VC
    MR --> JOIN{{"and_ join<br/>(wait for all 3)"}}
    CI --> JOIN
    VC --> JOIN

    subgraph SYNTH["Stage B — synthesis (sequential chain)"]
        BA["4 · Requirements Analyst → BRD<br/>reasoning tier"]
        BK["5 · Backlog Specialist → RICE backlog<br/>reasoning tier"]
        RW["6 · Report Writer → exec summary<br/><b>writing tier (lighter)</b>"]
        CR["7 · Critic / Red-Team → confidence score<br/>reasoning tier"]
    end

    JOIN --> BA --> BK --> RW --> CR
    CR --> OUT["Report → Markdown / HTML / JSON / PDF"]
```

**Legend — each tier is a primary model with an automatic fallback:**

| Tier | Primary (Gemini) | Fallback (Groq) |
|------|------------------|-----------------|
| 🧠 **Reasoning** (research, BA, backlog, critic) | `gemini-2.5-flash` | `llama-3.3-70b-versatile` |
| ✍️ **Writing** (report writer) | `gemini-2.5-flash-lite` | `llama-3.1-8b-instant` |

---

## 2. Workflow walkthrough (what actually happens)

1. **`@start ingest`** — the `DiscoveryState` (a typed Pydantic model) is populated from the inputs.
2. **Stage A — research (fan-out).** Three independent agents run, each a single-agent crew:
   - **Market Research** uses **web search (Serper)** to gather market sizing, trends, and target segments
     → returns a Markdown brief.
   - **Competitive Intel** uses **web search** to map competitors and produce a `CompetitorMatrix` + SWOT
     (a structured Pydantic object).
   - **Voice-of-Customer** uses a **custom CSV tool** (`tools/csv_feedback_tool.py`) to digest uploaded
     reviews → `VoCInsights` (sentiment, themes, pain points).
   - *(On free tiers these run sequentially with pacing; the topology still fans out and joins — see §6.)*
3. **`and_` join** — the Flow waits until all three research branches complete, then collects their outputs
   into `DiscoveryState`.
4. **Stage B — synthesis (sequential chain), each task feeding the next via `context`:**
   - **Requirements Analyst (BA)** synthesizes market + competitor + VoC into a **Business Requirements
     Document**.
   - **Backlog Specialist** turns the BRD into a **prioritized backlog** of user stories with **RICE** scores
     and MoSCoW labels (a `Backlog` object; `rice_score` is a Pydantic **computed field** so the model never
     does the arithmetic).
   - **Report Writer** assembles a tight **executive summary** + narrative from the BRD and backlog.
   - **Critic / Red-Team** reads the assembled work and produces a `CritiqueReport`: riskiest assumptions,
     weakest requirements, why the #1 backlog item might fail, and a **confidence score (0–1)**.
5. **Export** (`utils/report_export.py`) — the state is rendered to **Markdown / HTML / JSON / PDF** with
   structured sections as tables and the confidence score surfaced prominently.

---

## 3. Per-agent reference (role · tools · model · why)

| # | Agent | Stage | Tools | Reasoning need | Primary model | Fallback model | Output |
|---|-------|-------|-------|----------------|---------------|----------------|--------|
| 1 | Market Research Analyst | 🟢 research | web search | High — synthesize search into sizing/trends | `gemini-2.5-flash` | `llama-3.3-70b-versatile` | Markdown brief |
| 2 | Competitive Intelligence Analyst | 🟢 research | web search | High — comparative analysis + SWOT | `gemini-2.5-flash` | `llama-3.3-70b-versatile` | `CompetitorMatrix` |
| 3 | Voice-of-Customer Analyst | 🟢 research | CSV digest tool | High — theme/sentiment extraction | `gemini-2.5-flash` | `llama-3.3-70b-versatile` | `VoCInsights` |
| 4 | Requirements Analyst (BA) | 🔵 synthesis | — | **Highest** — fuse all research into a coherent BRD | `gemini-2.5-flash` | `llama-3.3-70b-versatile` | Markdown BRD |
| 5 | Product Backlog Specialist | 🔵 synthesis | — | High — prioritization (RICE/MoSCoW) | `gemini-2.5-flash` | `llama-3.3-70b-versatile` | `Backlog` |
| 6 | **Report Writer / Editor** | 🔵 synthesis | — | **Low** — fluent assembly, reasoning already done upstream | **`gemini-2.5-flash-lite`** | **`llama-3.1-8b-instant`** | Markdown report |
| 7 | Critic / Red-Team Reviewer | 🔵 synthesis | — | **Highest** — adversarial reasoning + calibration | `gemini-2.5-flash` | `llama-3.3-70b-versatile` | `CritiqueReport` |

Defined in: `config/agents.yaml` (roles), `config/tasks.yaml` (tasks), `crew.py` (model wiring),
`llm.py` (model selection + fallback), `flow.py` (orchestration).

---

## 4. Why these models — the selection rationale

The agents split cleanly into **two cognitive loads**, so they get two model tiers:

- **🧠 Reasoning tier** — research, requirements synthesis, prioritization, and red-teaming all require the
  model to *analyze, compare, infer, and self-critique*. These get the **more capable** model
  (`gemini-2.5-flash`; Groq fallback `llama-3.3-70b-versatile`). The **BA** and the **Critic** are the most
  reasoning-heavy (synthesis and adversarial critique), so they always sit in this tier.
- **✍️ Writing tier** — the **Report Writer** does not invent new analysis; it *assembles and tightens* what
  the upstream agents already produced. That is a **lighter, faster** task, so it uses a smaller model
  (`gemini-2.5-flash-lite`; Groq fallback `llama-3.1-8b-instant`). This **cuts latency and token cost** on the
  highest-volume text generation without hurting quality.

**Why two providers (Gemini + Groq), not one:** Gemini's free tier offers high token throughput (good for a
multi-agent run), while Groq offers fast, capable Llama models. Using Gemini as primary with Groq as a
drop-in fallback means a **transient limit or outage on one provider doesn't stop the pipeline** — and the
*same two-tier split* is mirrored on both, so quality is preserved whichever provider serves a given call.

Everything is **env-configurable** (no code change needed to swap models):
`ANALYST_MODEL`, `WRITER_MODEL`, `ANALYST_FALLBACK_MODEL`, `WRITER_FALLBACK_MODEL`.

---

## 5. Multi-provider failover (Gemini → Groq)

Implemented in `llm.py` (`_wrap_with_fallback`):

- Each agent LLM is **Gemini primary**. Its `call` is wrapped so that if Gemini raises a **rate/quota limit
  or a transient overload** (`is_rate_limit_error` matches `429` / `quota` / `resource_exhausted` /
  `503` / `overloaded` / `high demand` …), the call **transparently retries on the Groq fallback model** of
  the same tier.
- **Cross-provider message sanitization:** Gemini leaves provider-specific objects (google-genai `Part`,
  `tool` messages needing `tool_call_id`) in the history. Before handing off to Groq, the messages are
  reduced to clean `system`/`user` turns (`_plain_messages`) so the other provider accepts them.
- If the primary's key is missing entirely, the fallback is **promoted to primary** automatically; if no
  fallback is usable, it's dropped (so a single-provider setup still works).
- If *both* providers are exhausted, the run **fails gracefully** with a clear message
  (`RATE_LIMIT_HELP`) — it never silently degrades output quality.

---

## 6. Throttling & free-tier pacing

- **`max_rpm`** (the UI slider / `CREW_MAX_RPM`): the max LLM **requests per minute** a crew may make.
  CrewAI **sleeps** to stay under it. Higher = faster but more likely to hit a provider limit; lower = safer.
- **`PRODUCTPULSE_PACE_SECONDS`** (default `0` = off): a deliberate delay before each agent so a fast
  multi-agent burst stays under free-tier **per-minute** caps. Set to e.g. `22` for a smooth free-tier run
  (slower); leave `0` on a paid tier. This is an **orchestration** control — it does **not** change models or
  output length.

---

## 7. Other notable engineering decisions

- **Structured outputs** via Pydantic + `output_pydantic` (tasks 2/3/5/7) — typed, table-renderable results;
  `UserStory.rice_score` is a **computed field** (the LLM supplies reach/impact/confidence/effort, the score
  is derived — no model arithmetic).
- **CrewAI 1.14 + Groq `cache_breakpoint` fix** — CrewAI marks an Anthropic-style prompt-cache breakpoint
  that Groq's LiteLLM path doesn't strip; `llm.py` neutralizes it (harmless for all providers).
- **Robust demo path** — the Streamlit demo loads a cached report and does **not** import the heavy CrewAI
  stack at startup, so a public deploy is fast and memory-safe.

---

## 8. Interview talking points (say these)

- *"It's a **hybrid CrewAI Flow** — three research agents fan out, join, then a sequential synthesis chain
  ends in an **adversarial red-team critic** that scores its own confidence."*
- *"I route models **by cognitive load**: a capable reasoning model for research, requirements, prioritization
  and critique; a **lighter, faster model for the writer**, which only assembles — saving latency and tokens
  without quality loss."*
- *"It's **multi-provider**: **Gemini primary with automatic Groq fallback**, mirrored across both tiers, with
  **cross-provider message sanitization** so a Gemini→Groq handoff mid-tool-use doesn't break."*
- *"Failover triggers on **rate limits, quota exhaustion, and transient 503 overloads** — and if both providers
  are out, it **fails gracefully with guidance instead of degrading output**."*
- *"I debugged a real **CrewAI-1.14 + Groq `cache_breakpoint`** incompatibility and used a **diagnose-first**
  approach — a cheap probe confirmed the actual constraint (a **daily** Gemini request cap) before I changed
  anything."*

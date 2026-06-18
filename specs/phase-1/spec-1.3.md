# Spec 1.3 — .env.example (environment variable template)

- **Phase:** 1 — Scaffold & environment
- **Status:** READY
- **Depends on:** Spec 1.1 (folder tree)

## Objective
Create `.env.example` at the project root — the committed, **secret-free** template that documents every
environment variable the app reads. Users copy it to `.env` (git-ignored, added in Spec 1.4) and fill in
their keys. This spec also **locks the canonical env-var names** that later specs (Phase 4 LLM config,
Phase 5 crew/Flow) will rely on.

## Context (for an agent with no chat history)
Project = **ProductPulse**, a CrewAI 7-agent hybrid-Flow Business Analyst app (Python 3.13, Windows).
LLM backend = **Groq** (free) via LiteLLM; web search = **Serper** (free). Per
[`../../PROJECT_PLAN.md`](../../PROJECT_PLAN.md) §3 and §5: Groq powers all agents; the analysis agents
and the Critic use a 70b model, the report writer uses a lighter 8b model; the synthesis crew is throttled
with `max_rpm` for the Groq free tier. LiteLLM auto-reads `GROQ_API_KEY`; `SerperDevTool` auto-reads
`SERPER_API_KEY` — so those two names are fixed by the libraries and must not change.

## Environment
Work inside the project venv `.venv`. Use `.venv\Scripts\python.exe`. No installs. This spec writes one
text file; the values are **empty placeholders** — never put a real key in `.env.example`.

## Scope
- **In:** create `.env.example` at the project root with the exact content below.
- **Out (do NOT do here):** creating a real `.env` (that's the user's job), `.gitignore` (Spec 1.4),
  any code, or any install.

## Deliverable(s)
- `C:\Movie\Project_B.A(CrewAI)\.env.example` — **exactly** this content:

```text
# ProductPulse — environment variables
# 1) Copy this file to ".env"   (PowerShell:  Copy-Item .env.example .env)
# 2) Fill in your keys below.   ".env" is git-ignored — NEVER commit real keys.

# ============================ REQUIRED ============================
# Groq powers every agent. Free key (no card): https://console.groq.com  -> API Keys
GROQ_API_KEY=

# ========================== RECOMMENDED ==========================
# Serper = web search for the research agents. Free 2,500 searches: https://serper.dev
# Leave blank to fall back to a no-key search tool (configured later).
SERPER_API_KEY=

# ===================== OPTIONAL OVERRIDES =========================
# Sensible defaults are baked into the code; uncomment to override.

# Model for analysis agents + the Critic (needs reasoning):
# ANALYST_MODEL=groq/llama-3.3-70b-versatile

# Model for the report/formatting agent (lighter, saves free-tier tokens):
# WRITER_MODEL=groq/llama-3.1-8b-instant

# Requests-per-minute throttle for the synthesis crew (Groq free-tier safety):
# CREW_MAX_RPM=25
```

## Detailed requirements
1. Write the file verbatim as shown (comments and blank `KEY=` lines included).
2. The two real keys (`GROQ_API_KEY`, `SERPER_API_KEY`) must have **empty** values — no secrets.
3. The three override vars (`ANALYST_MODEL`, `WRITER_MODEL`, `CREW_MAX_RPM`) stay **commented out** so the
   code's built-in defaults apply unless a user opts in.
4. Save as UTF-8 with a trailing newline. Filename is exactly `.env.example` (leading dot, at project root).

## Acceptance criteria (checklist)
- [ ] `.env.example` exists at the project root.
- [ ] Contains uncommented `GROQ_API_KEY=` and `SERPER_API_KEY=` lines, both with **empty** values.
- [ ] Contains the three override vars as **commented** lines with the exact default model strings
      (`groq/llama-3.3-70b-versatile`, `groq/llama-3.1-8b-instant`) and `CREW_MAX_RPM=25`.
- [ ] No real secret/value is present anywhere in the file.
- [ ] No `.env` file was created; no other files changed.

## How to verify
From the project root, with the venv Python:
```powershell
.venv\Scripts\python.exe -c "import pathlib; t=pathlib.Path('.env.example').read_text(encoding='utf-8'); assert 'GROQ_API_KEY=' in t and 'SERPER_API_KEY=' in t, 'missing required keys'; assert 'GROQ_API_KEY=\n' in (t+'\n') or any(l.strip()=='GROQ_API_KEY=' for l in t.splitlines()), 'GROQ key must be empty'; assert any(l.strip()=='SERPER_API_KEY=' for l in t.splitlines()), 'SERPER key must be empty'; assert 'groq/llama-3.3-70b-versatile' in t and 'groq/llama-3.1-8b-instant' in t, 'model defaults missing'; assert not pathlib.Path('.env').exists(), '.env must NOT be created by this spec'; print('OK .env.example valid, no secrets, no .env')"
```
Expected: `OK .env.example valid, no secrets, no .env`

## Notes / handoff
- **Locked names (do not rename in later specs):** `GROQ_API_KEY`, `SERPER_API_KEY` (library-required);
  `ANALYST_MODEL`, `WRITER_MODEL`, `CREW_MAX_RPM` (our app config, read in Phase 4/5).
- Windows note: files beginning with a dot are normal; create with your editor or
  `New-Item -ItemType File -Name ".env.example"` then fill content (do **not** use `New-Item -Force` on an
  existing file — it truncates).
- When done, tell Claude **"spec 1.3 implemented"** for review.

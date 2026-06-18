# Spec 1.2 — requirements.txt (pinned dependencies)

- **Phase:** 1 — Scaffold & environment
- **Status:** READY
- **Depends on:** Spec 1.1 (venv + folder tree)

## Objective
Create the project's `requirements.txt` at the root, pinning the exact, Python-3.13-compatible
dependencies the app needs. This spec **writes the file only** — it does **not** install anything
(installation is Spec 1.6).

## Context (for an agent with no chat history)
Project = **ProductPulse**, a CrewAI 7-agent hybrid-Flow Business Analyst app (Python 3.13, Windows).
Stack per [`../../PROJECT_PLAN.md`](../../PROJECT_PLAN.md) §5: CrewAI + crewai-tools (Serper web search,
website scraping), Streamlit UI, pandas (custom CSV feedback tool), python-dotenv (config), and
`markdown` + `xhtml2pdf` for report export. All versions below were checked live on PyPI on 2026-06-16
and resolve on Python 3.13.

## Environment
Work inside the project venv `.venv` (created in Spec 1.1). Use `.venv\Scripts\python.exe` /
`.venv\Scripts\pip.exe`. **Do not install into the global interpreter.** No packages are installed in
this spec — only the requirements file is written.

## Scope
- **In:** create `requirements.txt` at the project root with the exact content below.
- **Out (do NOT do here):** running `pip install` (Spec 1.6), `.env.example` (1.3), `.gitignore` (1.4),
  sample data (1.5), or any code.

## Deliverable(s)
- `C:\Movie\Project_B.A(CrewAI)\requirements.txt` — **exactly** this content:

```text
# ProductPulse — pinned dependencies (Python 3.13)
# Install into the project venv only:  .venv\Scripts\pip.exe install -r requirements.txt

# --- Core multi-agent framework (released in lockstep; keep versions matched) ---
crewai==1.14.7
crewai-tools==1.14.7

# --- Web UI ---
streamlit==1.58.0

# --- Data / Voice-of-Customer CSV tool ---
pandas==2.2.3

# --- Configuration / secrets ---
python-dotenv==1.2.2

# --- Report export (Markdown -> HTML -> PDF) ---
markdown==3.10.2
xhtml2pdf==0.2.17
```

## Detailed requirements
1. Write the file verbatim as shown above (comments included — they make the file recruiter-readable).
2. Use exact `==` pins for all seven packages; keep `crewai` and `crewai-tools` both at `1.14.7`.
3. Save as UTF-8 with a trailing newline. Do not add or remove packages.

## Acceptance criteria (checklist)
- [ ] `requirements.txt` exists at the project root.
- [ ] It pins exactly these seven: `crewai==1.14.7`, `crewai-tools==1.14.7`, `streamlit==1.58.0`,
      `pandas==2.2.3`, `python-dotenv==1.2.2`, `markdown==3.10.2`, `xhtml2pdf==0.2.17`.
- [ ] No `pip install` was run in this spec; no packages added to the venv yet.
- [ ] No other files created.

## How to verify
From the project root, with the venv Python:
```powershell
# 1. File parses and shows the seven pinned requirements (ignores comment/blank lines):
.venv\Scripts\python.exe -c "import pathlib,re; lines=[l.strip() for l in pathlib.Path('requirements.txt').read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')]; print(len(lines),'reqs'); [print(l) for l in lines]; assert len(lines)==7"
```
Expected: prints `7 reqs` followed by the seven `name==version` lines.

Optional (network) — confirm the pins resolve on this interpreter **without installing**:
```powershell
.venv\Scripts\python.exe -m pip install --dry-run -r requirements.txt
```
Expected: pip reports the packages it *would* install and exits 0 (no resolution/conflict error).
If pip reports a dependency conflict (e.g. a transitive `pandas` constraint from crewai-tools), **stop and
report the exact message** — we'll adjust the pin in review rather than force it.

## Notes / handoff
- `crewai-tools==1.14.7` provides `SerperDevTool` (web search) and `ScrapeWebsiteTool` (scraping) used in
  Phase 5. Matching its version to `crewai` avoids version skew.
- `pandas==2.2.3` is intentionally chosen over the newer 3.0.x line to avoid pandas-3.0 breaking changes
  and maximize compatibility with crewai-tools; it fully supports Python 3.13.
- `xhtml2pdf` is the pure-Python PDF path (no GTK/WeasyPrint native deps) — important on Windows.
- The actual install + a `pip freeze` lock happen in Spec 1.6.
- When done, tell Claude **"spec 1.2 implemented"** for review.

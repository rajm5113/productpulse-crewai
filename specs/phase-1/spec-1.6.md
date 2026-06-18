# Spec 1.6 - Install dependencies into .venv + lock

- **Phase:** 1 - Scaffold & environment
- **Status:** READY  (implemented by Claude in-session, per your request)
- **Depends on:** Spec 1.1 (venv), Spec 1.2 (requirements.txt)

## Objective
Install the pinned dependencies **into the project venv `.venv`** (never global) and capture a fully
resolved `requirements.lock` (via `pip freeze`) so the exact environment is reproducible. This is the spec
that actually populates the environment and proves CrewAI 1.14.7 runs on this Python 3.13 machine.

## Context (for an agent with no chat history)
Project = **ProductPulse**, a CrewAI 7-agent hybrid-Flow Business Analyst app (Python 3.13, Windows).
`requirements.txt` pins: crewai 1.14.7, crewai-tools 1.14.7, streamlit 1.58.0, pandas 2.2.3,
python-dotenv 1.2.2, markdown 3.10.2, xhtml2pdf 0.2.17. This spec installs them into `.venv` and locks the
full transitive set. See [`../../PROJECT_PLAN.md`](../../PROJECT_PLAN.md) Phase 1.

## Environment
All commands use the **venv** interpreter (`.venv\Scripts\python.exe` / `.venv\Scripts\pip.exe`).
**Nothing is installed globally.** `.venv/` is git-ignored; `requirements.lock` is committed.

## Scope
- **In:** upgrade pip in the venv; `pip install -r requirements.txt`; write `requirements.lock`; verify
  imports + the `crewai` CLI.
- **Out (do NOT do here):** any application code, `.env` creation, or git operations.

## Deliverable(s)
1. A populated `.venv` (the seven pinned packages + their transitive deps) - **not** committed.
2. `C:\Movie\Project_B.A(CrewAI)\requirements.lock` - output of `pip freeze`, committed for reproducibility.

## Detailed requirements
1. Upgrade pip inside the venv:
   ```powershell
   .venv\Scripts\python.exe -m pip install --upgrade pip
   ```
2. Install the pinned requirements into the venv:
   ```powershell
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. Freeze the fully resolved environment to a lockfile:
   ```powershell
   .venv\Scripts\python.exe -m pip freeze > requirements.lock
   ```
4. If the resolver reports a conflict (e.g. a transitive `pandas` constraint from crewai-tools), capture
   the exact message and resolve by adjusting the pin in `requirements.txt` (record the change in the
   review), rather than forcing an incompatible install.

## Acceptance criteria (checklist)
- [ ] `import crewai` works under the venv and `crewai.__version__ == "1.14.7"`.
- [ ] These import without error under the venv: `crewai_tools`, `streamlit`, `pandas`, `dotenv`,
      `markdown`, `xhtml2pdf`.
- [ ] `pandas.__version__` starts with `2.2`.
- [ ] The `crewai` CLI runs: `.venv\Scripts\crewai.exe version` prints a version.
- [ ] `requirements.lock` exists at the project root and contains `crewai==1.14.7` and
      `crewai-tools==1.14.7`.
- [ ] Nothing was installed into the global interpreter.

## How to verify
From the project root, with the venv Python:
```powershell
.venv\Scripts\python.exe -c "import crewai, crewai_tools, streamlit, pandas, dotenv, markdown, xhtml2pdf; print('crewai', crewai.__version__); print('pandas', pandas.__version__)"
.venv\Scripts\crewai.exe version
.venv\Scripts\python.exe -c "import pathlib; t=pathlib.Path('requirements.lock').read_text(encoding='utf-8'); assert 'crewai==1.14.7' in t and 'crewai-tools==1.14.7' in t; print('lock OK,', len(t.splitlines()), 'pinned packages')"
```
Expected: `crewai 1.14.7`, `pandas 2.2.x`, a crewai CLI version line, and `lock OK, <N> pinned packages`.

## Notes / handoff
- This spec was implemented by Claude in-session (the venv is on this machine). The actual install result,
  any pin adjustments, and the verification output are recorded in `spec-1.6.review.md`.
- `requirements.lock` is the reproducible artifact; `requirements.txt` stays the human-readable pin list.
- After this spec, Phase 1 is complete and the environment is ready for Phase 2 (data models).

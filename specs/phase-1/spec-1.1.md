# Spec 1.1 — Project venv + folder tree + Python package skeleton

- **Phase:** 1 — Scaffold & environment
- **Status:** READY
- **Depends on:** none (first implementable spec)

## Objective
Create the project's **virtual environment (`.venv`)** and its **directory structure + empty Python
package skeleton**, so every later spec runs inside an isolated environment and has a correct, importable
place to drop its code. This spec creates the venv plus **folders and package-init files only** — no
third-party dependencies, no logic, no config content.

## Context (for an agent with no chat history)
Project = **ProductPulse**, an AI Business Analyst portfolio app built on **CrewAI 1.14.7**, Python
**3.13**, Windows. It will orchestrate **7 agents** in a hybrid **CrewAI Flow** (3 research agents in
parallel → join → sequential synthesis chain: Requirements → Backlog → Report → Critic). UI = Streamlit.
The authoritative design and full target tree are in [`../../PROJECT_PLAN.md`](../../PROJECT_PLAN.md)
section **§6**. Build exactly that tree's folders here; later specs fill in the files.

The project root is `C:\Movie\Project_B.A(CrewAI)\` (note the parentheses in the folder name — this is
fine on Windows; do not rename it).

## Environment
**This spec creates the venv.** Use the **global** Python 3.13 **only** to run `python -m venv .venv`.
After that, every command (including this spec's verify step) uses the venv Python:
`.venv\Scripts\python.exe` (or activate with `.\.venv\Scripts\Activate.ps1`). **Never install anything
into the global interpreter.** No `pip install` happens in this spec (dependencies arrive in Spec 1.6).

## Scope
- **In:** create `.venv`; create the directories below; add `__init__.py` to the Python packages; add
  `.gitkeep` (empty file) to directories that must exist in git but are otherwise empty for now.
- **Out (do NOT do in this spec):** `requirements.txt` (spec 1.2), `.env.example` (1.3), `.gitignore`
  (1.4), `data/sample_reviews.csv` (1.5), `pip install` of dependencies (1.6), and **any** module logic
  (`models.py`, `crew.py`, `flow.py`, `main.py`, `app.py`, tools, utils — their own later specs).
  Do not add stub `.py` files beyond the `__init__.py` files listed here.

## Deliverable(s)
1. A virtual environment at the project root: **`.venv/`** (created with the global Python 3.13).
2. The directory tree below (relative to the project root):
```
src/
├─ __init__.py
└─ product_discovery/
   ├─ __init__.py
   ├─ config/
   │  └─ .gitkeep            # agents.yaml / tasks.yaml arrive in Phase 5
   └─ tools/
      └─ __init__.py
utils/
└─ __init__.py
scripts/
└─ .gitkeep                  # check_setup.py arrives in Phase 4 (run as a file, not a package)
data/
└─ .gitkeep                  # sample_reviews.csv arrives in spec 1.5
outputs/
└─ .gitkeep                  # generated reports land here at runtime
```

> `app.py` lives at the project root but is created in Phase 7 — **not** in this spec.

## Detailed requirements
1. **Create the venv first**, from the project root, using the global Python 3.13:
   ```powershell
   python -m venv .venv
   ```
   Confirm `.venv\Scripts\python.exe` exists and reports Python 3.13.x:
   ```powershell
   .venv\Scripts\python.exe --version
   ```
2. Create every directory shown above. In PowerShell use `New-Item -ItemType Directory -Force <path>`.
3. Create the four `__init__.py` files with this exact content:
   - `src/__init__.py` → **empty file** (0 bytes is fine, or a single comment line).
   - `src/product_discovery/__init__.py`:
     ```python
     """ProductPulse — AI Business Analyst Crew (CrewAI)."""

     __version__ = "0.1.0"
     ```
   - `src/product_discovery/tools/__init__.py`:
     ```python
     """Custom CrewAI tools for ProductPulse."""
     ```
   - `utils/__init__.py`:
     ```python
     """Utility helpers for report assembly and export."""
     ```
4. Create empty `.gitkeep` files (0 bytes) in: `src/product_discovery/config/`, `scripts/`, `data/`,
   `outputs/`.
5. Do not create `requirements.txt`, `.env*`, `.gitignore`, any `.yaml`, or any other `.py` file.

## Acceptance criteria (checklist)
- [ ] `.venv/` exists and `.venv\Scripts\python.exe --version` prints `Python 3.13.x`.
- [ ] All directories in the deliverable tree exist under the project root.
- [ ] `src/__init__.py`, `src/product_discovery/__init__.py`, `src/product_discovery/tools/__init__.py`,
      and `utils/__init__.py` all exist (the latter three with the specified docstrings).
- [ ] `.gitkeep` files exist in `src/product_discovery/config/`, `scripts/`, `data/`, `outputs/`.
- [ ] No extra files were created (no requirements/env/gitignore/yaml/stub modules); nothing installed globally.
- [ ] `src/product_discovery/__init__.py` defines `__version__ = "0.1.0"`.
- [ ] The packages import cleanly under the **venv** Python (see verify step) — these are pure-stdlib,
      empty packages, so no dependencies are required.

## How to verify
Run from the **project root** (`C:\Movie\Project_B.A(CrewAI)\`) using the **venv** Python:

```powershell
.venv\Scripts\python.exe --version
.venv\Scripts\python.exe -c "import src.product_discovery as p, src.product_discovery.tools, utils; print('OK', p.__version__)"
```
Expected output:
```
Python 3.13.5
OK 0.1.0
```
Also confirm the folders exist:
```powershell
Get-ChildItem -Recurse -Directory | Select-Object FullName
```

## Notes / handoff
- Target environment: Windows 11, Python 3.13.5. Keep everything cross-platform and stdlib-only.
- The global Python is used **only** to bootstrap the venv; the venv itself is Python 3.13.x, which
  CrewAI 1.14.7 supports. **Nothing is installed globally**, now or in any later spec.
- `.gitkeep` is a conventional **empty** placeholder so Git tracks an otherwise-empty directory; it has
  no special meaning to Python.
- `scripts/` is intentionally **not** a Python package (no `__init__.py`) — its future `check_setup.py`
  runs as a standalone file. `src/`, `src/product_discovery/`, `src/product_discovery/tools/`, and
  `utils/` **are** packages (they get `__init__.py`).
- Rationale for `src/__init__.py`: the plan invokes the app via `python -m src.product_discovery.main`,
  so `src` must be an importable package.
- When done, tell Claude **"spec 1.1 implemented"** for review against the acceptance criteria above.

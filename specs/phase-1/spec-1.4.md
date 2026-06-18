# Spec 1.4 - .gitignore

- **Phase:** 1 - Scaffold & environment
- **Status:** READY
- **Depends on:** Spec 1.1 (folder tree), Spec 1.3 (.env.example exists)

## Objective
Create `.gitignore` at the project root so the venv, real secrets, Python caches, and runtime-generated
reports stay out of version control - while keeping the committed template `.env.example`, the curated
`outputs/samples/`, and `.gitkeep` placeholders tracked.

## Context (for an agent with no chat history)
Project = **ProductPulse**, a CrewAI Business Analyst app (Python 3.13, Windows). Per
[`../../PROJECT_PLAN.md`](../../PROJECT_PLAN.md) §6, the repo must ignore `.venv/`, `.env`, `outputs/`
(runtime reports), and Python cache files, but **keep** `.env.example`, `outputs/samples/` (sample report
committed for recruiters), and `requirements.txt`. There is **no git repo yet** - this spec only writes the
file; it does not run `git init`.

## Environment
Work inside the project venv `.venv`. Use `.venv\Scripts\python.exe`. No installs. Authored content is
**ASCII-only** (no em-dashes / box-drawing) to keep it console-clean.

## Scope
- **In:** create `.gitignore` at the project root with the exact content below.
- **Out (do NOT do here):** `git init`, any commit, sample data (Spec 1.5), installing deps (Spec 1.6),
  or any code.

## Deliverable(s)
- `C:\Movie\Project_B.A(CrewAI)\.gitignore` - **exactly** this content (ASCII only):

```text
# ProductPulse - .gitignore

# Python bytecode / caches
__pycache__/
*.py[cod]
*$py.class
*.egg-info/
.pytest_cache/
.mypy_cache/

# Virtual environment (recreate from requirements.txt)
.venv/
venv/
env/

# Secrets - real env files (the committed template is .env.example)
.env
.env.*
!.env.example

# Runtime-generated reports - keep curated samples + the dir placeholder
/outputs/*
!/outputs/.gitkeep
!/outputs/samples/

# OS / editor cruft
.DS_Store
Thumbs.db
.idea/
.vscode/
```

## Detailed requirements
1. Write the file verbatim as shown (ASCII only; comments included).
2. Keep the negation order intact: `.env.*` is ignored, then `!.env.example` re-includes the template;
   `/outputs/*` is ignored, then `!/outputs/.gitkeep` and `!/outputs/samples/` re-include those.
3. Save as UTF-8 (ASCII content) with a trailing newline. Filename is exactly `.gitignore` at project root.

## Acceptance criteria (checklist)
- [ ] `.gitignore` exists at the project root.
- [ ] Ignores `.venv/`, `.env`, `__pycache__/`, `*.pyc` (via `*.py[cod]`), and `/outputs/*`.
- [ ] Re-includes `!.env.example`, `!/outputs/.gitkeep`, `!/outputs/samples/`.
- [ ] Content is ASCII-only (no bytes > 127).
- [ ] No other files created; no `git init` run.

## How to verify
From the project root, with the venv Python (pure content checks - no git required):
```powershell
.venv\Scripts\python.exe -c "import pathlib; p=pathlib.Path('.gitignore'); b=p.read_bytes(); assert b, 'empty'; assert all(c<128 for c in b), 'non-ASCII byte found'; t=b.decode('ascii'); req=['.venv/','.env','__pycache__/','*.py[cod]','/outputs/*','!.env.example','!/outputs/samples/']; missing=[r for r in req if r not in t]; assert not missing, 'missing: '+str(missing); print('OK .gitignore valid, ASCII-only, all patterns present')"
```
Expected: `OK .gitignore valid, ASCII-only, all patterns present`

## Notes / handoff
- Git is not initialized yet (that comes in Phase 9). Once it is, a sanity check would be
  `git check-ignore .venv .env` returning those paths - but that is **out of scope** here.
- `requirements.txt` is intentionally **not** ignored (it must be committed). The future
  `requirements.lock` from Spec 1.6 is also committed - do not add it to `.gitignore`.
- When done, tell Claude **"spec 1.4 implemented"** for review.

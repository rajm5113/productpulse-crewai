# Specs — spec-driven build workflow

This folder holds **one self-contained specification per build spec**, so an external coding agent
(e.g. **Gemini 3 Flash/Pro** or **Claude Sonnet 4.6** inside **Antigravity**) can implement each piece
**without needing our chat history**. Each spec file is the full contract for that unit of work.

The master plan lives in [`../PROJECT_PLAN.md`](../PROJECT_PLAN.md). Specs are the per-step breakdown of it.

---

## ⚠️ Environment rule — MANDATORY for every spec

**All implementation and verification happens inside the project virtual environment `.venv` — never the
global / system Python.** No package is ever installed globally.

- The global interpreter is used **exactly once**: to *create* the venv in **Spec 1.1**
  (`python -m venv .venv`). After that, every `pip install` and every `python ...` uses `.venv`.
- Windows (PowerShell): activate with `.\.venv\Scripts\Activate.ps1`, **or** call the venv Python
  directly: `.venv\Scripts\python.exe ...` and `.venv\Scripts\pip.exe ...`.
- Every spec's **How to verify** commands are run with the venv Python.
- If `.venv` does not exist yet, the implementer must create it (per Spec 1.1) before doing anything else.

---

## Folder convention — specs live directly in their phase folder (no per-spec subfolders)

```
specs/
├─ README.md                       <- this file (workflow + template)
├─ phase-0/
│  ├─ spec-0.1.md
│  └─ spec-0.1.review.md           <- review notes, added AFTER implementation (author: Claude)
├─ phase-1/
│  ├─ spec-1.1.md
│  ├─ spec-1.2.md
│  └─ ...
└─ ...
```

- **One Markdown file per spec**, named `spec-<phase>.<n>.md`, placed **directly** inside `phase-<phase>/`.
- Review notes go in a **sibling** file `spec-<phase>.<n>.review.md` in the same phase folder.
- **Code does NOT live here.** Implementations go into the real project tree (`src/`, `app.py`, `data/`, …)
  exactly as named in each spec. The `specs/` folder holds only the **contracts** and **review records**.

---

## The loop (per spec)

1. **Author** — Claude writes `spec-X.Y.md` (status `READY`) and nods you.
2. **Implement** — you hand the spec file to your external agent in Antigravity; it writes code into the
   real project tree, **working inside `.venv`**.
3. **Hand back** — you tell Claude *"spec X.Y implemented"*.
4. **Review** — Claude checks the code against the spec's **Acceptance Criteria** (verifying with the venv
   Python), writes `spec-X.Y.review.md`, and either ✅ approves or 🔁 lists fixes.
5. **Next** — on approval, Claude authors the next spec.

**Status values:** `DRAFT` → `READY` → `IMPLEMENTED` → `✅ REVIEWED` (or `🔁 CHANGES REQUESTED`)

---

## Spec template (every spec follows this)

```markdown
# Spec <ID> — <Title>

- **Phase:** <n> — <phase name>
- **Status:** READY
- **Depends on:** <prior spec IDs, or "none">

## Objective
<one or two sentences: what this spec produces and why>

## Context (for an agent with no chat history)
<project = ProductPulse, a CrewAI 7-agent hybrid Flow BA app; LLM = Groq; relevant decisions;
pointers to PROJECT_PLAN.md sections>

## Environment
Work inside the project venv `.venv` (see specs/README.md). Use `.venv\Scripts\python.exe` /
`.venv\Scripts\pip.exe` (or activate first). Never install into the global interpreter.

## Scope
- **In:** <exactly what to build>
- **Out:** <what NOT to touch in this spec>

## Deliverable(s)
- <file path(s) to create/modify, with their purpose>

## Detailed requirements
<numbered, concrete, unambiguous build steps + any code-shape/signatures expected>

## Acceptance criteria (checklist)
- [ ] <objectively checkable condition>
- [ ] ...

## How to verify
<exact command(s) to run with the venv Python, and the expected result>

## Notes / handoff
<gotchas, Windows specifics, links, anything the implementer should know>
```

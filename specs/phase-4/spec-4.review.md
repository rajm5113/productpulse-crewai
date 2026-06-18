# Review - Phase 4 (LLM config + connectivity smoke test) - specs 4.1-4.3

- **Reviewed:** 2026-06-17
- **Implemented by:** Claude (in-session, per user request)
- **Files:** `src/product_discovery/llm.py`, `scripts/check_setup.py`
- **Verdict:** APPROVED (PASS), with one item pending the user's API key (4.2 live call)

## Headline finding (and fix)
CrewAI 1.14 made LiteLLM optional and **Groq is not a native provider**, so `LLM(model="groq/...")`
failed until **`litellm==1.89.1`** was added to `requirements.txt` and installed (`requirements.lock`
regenerated -> 176 packages). With litellm, both Groq models construct (`is_litellm=True`).

## Results
| Spec | Capability | Result |
|------|-----------|--------|
| 4.1 | LLM factories (analyst 70b / writer 8b) + env overrides + litellm fix | PASS |
| 4.2 | `check_setup.py` smoke test (graceful, clear PASS/FAIL/WARN) | PASS for run/handling; **live Groq call pending user key** |
| 4.3 | documented expected output in the script header | PASS |

## Verification output (no `.env` present)
```
analyst: groq/llama-3.3-70b-versatile | writer: groq/llama-3.1-8b-instant
groq key present: False | serper present: False

$ python scripts/check_setup.py
[FAIL] GROQ_API_KEY not set -> copy .env.example to .env and add your key (console.groq.com)
[WARN] SERPER_API_KEY not set -> web search will use the no-key fallback
Some required checks FAILED (see above).
exit code: 1
```

## To finish 4.2 (you, ~2 min)
1. `Copy-Item .env.example .env`
2. Paste your Groq key into `.env` (`GROQ_API_KEY=...`); optionally Serper.
3. `.venv\Scripts\python.exe scripts\check_setup.py` -> expect `[PASS] Groq completion -> OK`.

## Note
- LiteLLM prints a one-time WARNING if it cannot fetch its remote model-cost map (network); it falls back
  to a local copy and is harmless.

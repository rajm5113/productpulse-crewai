"""ProductPulse setup / connectivity smoke test.

Verifies the environment is ready to run the crew:
  1. an LLM provider key is set (GEMINI_API_KEY primary, GROQ_API_KEY fallback),
  2. a tiny live completion via the configured analyst LLM succeeds, and
  3. whether SERPER_API_KEY is present (web search; optional - there is a no-key fallback).

Usage (from the project root, inside the venv):
    .venv\\Scripts\\python.exe scripts\\check_setup.py

Expected output (Gemini primary configured):
    [PASS] GEMINI_API_KEY found
    [PASS] GROQ_API_KEY found
    [PASS] LLM completion (gemini/gemini-2.5-flash) -> OK
    [PASS] SERPER_API_KEY found
    All required checks passed.

With no LLM key it prints a clear [FAIL] and exits non-zero (it does not crash).
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.product_discovery import llm  # noqa: E402


def main() -> int:
    required_ok = True

    gem = llm.gemini_api_key_present()
    groq = llm.groq_api_key_present()
    print(("[PASS] " if gem else "[----] ") + "GEMINI_API_KEY " + ("found" if gem else "not set"))
    print(("[PASS] " if groq else "[----] ") + "GROQ_API_KEY " + ("found" if groq else "not set"))
    if not (gem or groq):
        print("[FAIL] No LLM provider key set. Add GEMINI_API_KEY (primary) and/or GROQ_API_KEY (fallback) to .env.")
        required_ok = False

    if gem or groq:
        try:
            model = llm.get_analyst_llm()
            reply = model.call("Reply with exactly: OK")
            print(f"[PASS] LLM completion ({model.model}) -> {str(reply).strip()[:40]}")
        except Exception as exc:  # noqa: BLE001
            print(f"[FAIL] LLM completion error: {exc}")
            required_ok = False

    if llm.serper_api_key_present():
        print("[PASS] SERPER_API_KEY found")
    else:
        print("[WARN] SERPER_API_KEY not set -> web search will use the no-key fallback")

    print("All required checks passed." if required_ok else "Some required checks FAILED (see above).")
    return 0 if required_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""CLI entrypoint for ProductPulse.

Kicks off the hybrid Flow for a product idea and writes a report to outputs/.

Usage (from the project root, inside the venv):
    .venv\\Scripts\\python.exe -m src.product_discovery.main ^
        --name "TaskFlow" ^
        --description "a project-management app for small teams" ^
        --target-market "small software teams" ^
        --reviews data/sample_reviews.csv

Requires GROQ_API_KEY in .env. SERPER_API_KEY is optional (enables web search).
"""

from __future__ import annotations

import argparse
import sys

# CrewAI logs emoji; force UTF-8 so the Windows console (cp1252) does not crash.
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:  # noqa: BLE001
    pass

from .flow import run_flow  # noqa: E402
from .llm import RATE_LIMIT_HELP, groq_api_key_present, is_rate_limit_error  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="ProductPulse - AI Business Analyst Crew")
    p.add_argument("--name", required=True, help="Product or feature name")
    p.add_argument("--description", required=True, help="One-line product description")
    p.add_argument("--target-market", default="", help="Target market or persona (optional)")
    p.add_argument("--reviews", default="", help="Path to a customer-reviews CSV (optional)")
    p.add_argument("--outdir", default="outputs", help="Output directory (default: outputs)")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    if not groq_api_key_present():
        print("[ERROR] GROQ_API_KEY not set. Copy .env.example to .env and add your Groq key.")
        return 1

    print(f"Running ProductPulse for: {args.name}")
    print("  (research agents run in parallel, then a sequential synthesis + red-team critique)\n")

    try:
        state = run_flow(args.name, args.description, args.target_market, args.reviews)
    except Exception as exc:  # noqa: BLE001
        if is_rate_limit_error(exc):
            print("\n[GROQ RATE LIMIT]\n" + RATE_LIMIT_HELP)
            print(f"\nOriginal error: {exc}")
            return 2
        raise

    from utils.report_export import export_report  # noqa: E402  (top-level package; project root on path)

    paths = export_report(state, outdir=args.outdir)
    print("\nReport written:")
    for label, path in paths.items():
        print(f"  {label:>8}: {path}")
    if state.critique is not None:
        print(f"\nRed-team confidence: {state.critique.confidence:.2f} - {state.critique.verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

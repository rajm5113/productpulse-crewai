"""CrewAI tool: summarize a customer-reviews CSV into a compact, token-safe digest.

The Voice-of-Customer agent calls this tool with the path to an uploaded reviews
CSV. It auto-detects the review-text column (and a rating column if present),
computes a rating distribution, and returns a representative, length-capped sample
of reviews. It degrades gracefully: when there is no usable data the result begins
with 'NO_REVIEWS:' so the agent can proceed and note the absence instead of crashing.

``summarize_reviews_csv`` is also importable directly (e.g. by the UI) without the
agent layer.
"""

from __future__ import annotations

import os

import pandas as pd
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

# Column-name candidates for auto-detection (matched case-insensitively, exact then substring).
_TEXT_CANDIDATES = [
    "review_text", "review", "reviews", "text", "comment", "comments",
    "feedback", "body", "content", "message", "description",
]
_RATING_CANDIDATES = ["rating", "ratings", "stars", "star_rating", "score", "rate"]

_MAX_LEN = 300  # per-review character cap (token control)


def _detect_column(columns, candidates):
    """Return the original column name matching a candidate (exact, then substring), else None."""
    lower = {str(c).lower().strip(): c for c in columns}
    for cand in candidates:
        if cand in lower:
            return lower[cand]
    for cand in candidates:
        for lc, original in lower.items():
            if cand in lc:
                return original
    return None


def _truncate(text):
    text = " ".join(str(text).split())
    return text if len(text) <= _MAX_LEN else text[: _MAX_LEN - 3] + "..."


def _representative_sample(df, text_col, ratings, max_samples):
    """Pick up to ``max_samples`` non-empty reviews, biased to a spread of lowest- and
    highest-rated when ratings are available (so pain points and delights both show)."""
    texts = df[text_col].astype(str).map(lambda s: s.strip())
    mask = texts.str.len() > 0
    work = df.loc[mask].copy()
    work["__text"] = texts.loc[mask]

    if ratings is not None:
        work["__rating"] = ratings.loc[mask]
        work = work.sort_values("__rating", na_position="last")
        if len(work) > max_samples:
            half = max_samples // 2
            work = pd.concat([work.head(half), work.tail(max_samples - half)])
        rows = []
        for _, r in work.iterrows():
            rv = r["__rating"]
            prefix = f"[{int(rv)}-star] " if pd.notna(rv) else ""
            rows.append(prefix + _truncate(r["__text"]))
        return rows

    return [_truncate(t) for t in work["__text"].head(max_samples).tolist()]


def summarize_reviews_csv(csv_path, max_samples=20):
    """Return a compact text digest of a reviews CSV (used by the VoC agent).

    On any failure (missing/empty/unreadable file, or no detectable text column) it
    returns a string starting with 'NO_REVIEWS:' rather than raising.
    """
    if not csv_path or not os.path.exists(csv_path):
        return f"NO_REVIEWS: file not found at '{csv_path}'. Proceed without customer-review data."
    try:
        df = pd.read_csv(csv_path)
    except Exception as exc:  # noqa: BLE001 - any parse error degrades gracefully
        return f"NO_REVIEWS: could not read CSV ('{exc}'). Proceed without customer-review data."
    if df.empty:
        return "NO_REVIEWS: the CSV has no rows. Proceed without customer-review data."

    text_col = _detect_column(df.columns, _TEXT_CANDIDATES)
    if text_col is None:
        object_cols = [c for c in df.columns if df[c].dtype == object]
        if not object_cols:
            return "NO_REVIEWS: no text/review column found. Proceed without customer-review data."
        # Fall back to the wordiest text column.
        text_col = max(object_cols, key=lambda c: df[c].astype(str).str.len().mean())
    rating_col = _detect_column(df.columns, _RATING_CANDIDATES)

    total = len(df)
    out = [
        f"REVIEW DIGEST (source: {os.path.basename(csv_path)})",
        f"Total reviews: {total}",
        f"Text column: '{text_col}'"
        + (f" | Rating column: '{rating_col}'" if rating_col else " | No rating column"),
    ]

    ratings = None
    if rating_col is not None:
        ratings = pd.to_numeric(df[rating_col], errors="coerce")
        valid = ratings.dropna()
        if not valid.empty:
            out.append(f"Average rating: {round(valid.mean(), 2)} (rated reviews: {len(valid)})")
            dist = valid.round().astype(int).value_counts().sort_index()
            out.append("Rating distribution: " + ", ".join(f"{int(k)}-star: {int(v)}" for k, v in dist.items()))

    out.append("")
    samples = _representative_sample(df, text_col, ratings, max_samples)
    out.append(f"Representative reviews ({len(samples)} of {total}):")
    out.extend(f"  - {s}" for s in samples)
    return "\n".join(out)


class CSVFeedbackInput(BaseModel):
    """Arguments for the CSV feedback tool."""

    csv_path: str = Field(..., description="Absolute or relative path to the customer-reviews CSV file.")
    max_samples: int = Field(20, description="Maximum number of representative review snippets to include.")


class CSVFeedbackTool(BaseTool):
    name: str = "Customer Review CSV Summarizer"
    description: str = (
        "Read a customer-reviews CSV and return a compact, token-safe digest: total review count, "
        "rating distribution and average (when a rating column exists), and a representative sample of "
        "reviews (a spread of the lowest- and highest-rated). Use this to analyze the Voice of the "
        "Customer. If no reviews are available the result starts with 'NO_REVIEWS:'."
    )
    args_schema: type[BaseModel] = CSVFeedbackInput

    def _run(self, csv_path: str, max_samples: int = 20) -> str:
        return summarize_reviews_csv(csv_path, max_samples)

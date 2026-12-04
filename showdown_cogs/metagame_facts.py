"""Deterministic facts Cog for a future metagame-briefing Op."""

from __future__ import annotations

from pathlib import Path

from showdown_app.analytics import (
    compute_first_ko_summary,
    compute_meta_summary,
    compute_usage_movers,
)


def run_metagame_facts_cog(
    dataset_path: Path | str,
    minimum_rating: int = 0,
) -> dict:
    """Return JSON-friendly facts for an explanation or review Cog.

    This boundary intentionally contains no model call. It gives a later AI
    Cog structured facts to explain, keeping calculation and interpretation
    separate.
    """

    movers, mover_summary = compute_usage_movers(dataset_path, minimum_rating)
    return {
        "summary": compute_meta_summary(dataset_path, minimum_rating),
        "first_ko": compute_first_ko_summary(dataset_path, minimum_rating),
        "usage_movers": movers.to_dicts(),
        "usage_mover_summary": mover_summary,
        "minimum_rating": minimum_rating,
    }

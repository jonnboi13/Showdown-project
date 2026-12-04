"""First-KO analysis and linked evidence as a structured Cog result."""

from __future__ import annotations

from pathlib import Path

from showdown_app.analytics import (
    compute_first_ko_by_rating,
    compute_first_ko_by_strategy,
    compute_tied_ko_by_strategy,
    compute_first_ko_by_turn,
    compute_first_ko_summary,
    compute_recovery_by_strategy_and_turn,
    get_first_ko_matches,
    get_tied_ko_matches,
)


def run_first_ko_evidence_cog(
    dataset_path: Path | str,
    minimum_rating: int = 0,
    evidence_limit: int = 25,
) -> dict:
    """Return the first-KO finding, subgroup tables, and source battles."""
    return {
        "summary": compute_first_ko_summary(dataset_path, minimum_rating),
        "by_turn": compute_first_ko_by_turn(
            dataset_path,
            minimum_rating,
        ).to_dicts(),
        "by_rating": compute_first_ko_by_rating(
            dataset_path,
            minimum_rating,
        ).to_dicts(),
        "by_strategy": compute_first_ko_by_strategy(
            dataset_path,
            minimum_rating,
        ).to_dicts(),
        "recovery_by_strategy_and_turn": compute_recovery_by_strategy_and_turn(
            dataset_path,
            minimum_rating,
        ).to_dicts(),
        "tied_by_strategy": compute_tied_ko_by_strategy(
            dataset_path,
            minimum_rating,
        ).to_dicts(),
        "evidence": get_first_ko_matches(
            dataset_path,
            minimum_rating,
            limit=evidence_limit,
        ).to_dicts(),
        "tied_evidence": get_tied_ko_matches(
            dataset_path,
            minimum_rating,
            limit=evidence_limit,
        ).to_dicts(),
        "minimum_rating": minimum_rating,
        "evidence_limit": evidence_limit,
    }

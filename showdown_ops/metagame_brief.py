"""Compose quality, metagame, and evidence Cogs into one briefing package."""

from __future__ import annotations

from pathlib import Path

from showdown_cogs import (
    run_dataset_quality_cog,
    run_first_ko_evidence_cog,
    run_metagame_facts_cog,
)


def run_metagame_brief_op(
    dataset_path: Path | str,
    minimum_rating: int = 0,
    evidence_limit: int = 25,
) -> dict:
    """Return an AI-ready briefing package without calling an AI provider."""
    return {
        "op": "metagame-brief",
        "op_version": 1,
        "inputs": {
            "dataset_path": str(dataset_path),
            "minimum_rating": minimum_rating,
            "evidence_limit": evidence_limit,
        },
        "frames": [
            "pokemon-analysis",
            "evidence-policy",
            "user-experience",
        ],
        "pipeline_review": run_dataset_quality_cog(dataset_path),
        "facts": run_metagame_facts_cog(dataset_path, minimum_rating),
        "first_ko_evidence": run_first_ko_evidence_cog(
            dataset_path,
            minimum_rating,
            evidence_limit,
        ),
        "ai_provider_required": False,
    }

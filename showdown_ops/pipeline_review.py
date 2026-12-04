"""Pipeline review Op."""

from __future__ import annotations

from pathlib import Path

from showdown_cogs import run_dataset_quality_cog


def run_pipeline_review_op(dataset_path: Path | str) -> dict:
    """Run the complete deterministic review currently defined for a dataset."""
    return {
        "op": "pipeline-review",
        "op_version": 1,
        "frames": ["pipeline-transparency", "evidence-policy"],
        "report": run_dataset_quality_cog(dataset_path),
        "ai_provider_required": False,
    }

"""Replay intake Op."""

from __future__ import annotations

from showdown_cogs import run_replay_parser_cog


def run_replay_intake_op(match_id: str, payload: dict) -> dict:
    """Parse one replay and package the result for review or later analysis."""
    return {
        "op": "replay-intake",
        "op_version": 1,
        "frames": ["pokemon-analysis", "pipeline-transparency"],
        "result": run_replay_parser_cog(match_id, payload),
        "ai_provider_required": False,
    }

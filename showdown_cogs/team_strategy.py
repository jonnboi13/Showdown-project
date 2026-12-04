"""Explainable team-strategy classification as a reusable Cog."""

from __future__ import annotations

from typing import Iterable

from showdown_pipeline.strategy import classify_team_strategy


def run_team_strategy_cog(
    pokemon: Iterable[str],
    moves: Iterable[str] | None = None,
) -> dict:
    """Classify a roster and return its label, tags, and evidence."""
    return classify_team_strategy(pokemon, moves).to_dict()

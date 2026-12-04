"""Command-line access to Showdown Meta Lab Cogs and Ops."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from showdown_ops import (
    run_metagame_brief_op,
    run_pipeline_review_op,
    run_replay_intake_op,
)


def _write_result(result: dict, output_path: Path | None) -> None:
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if output_path is None:
        print(rendered)
        return
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(f"{rendered}\n", encoding="utf-8")
    print(f"Wrote {output_path}")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run deterministic Pokémon Showdown Cogs and Ops.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    review = commands.add_parser(
        "pipeline-review",
        help="Check schema, pair integrity, duplicates, and coverage.",
    )
    review.add_argument("dataset", type=Path)
    review.add_argument("--output", type=Path)

    briefing = commands.add_parser(
        "metagame-brief",
        help="Build a structured metagame and evidence briefing.",
    )
    briefing.add_argument("dataset", type=Path)
    briefing.add_argument("--minimum-rating", type=int, default=0)
    briefing.add_argument("--evidence-limit", type=int, default=25)
    briefing.add_argument("--output", type=Path)

    replay = commands.add_parser(
        "replay-intake",
        help="Parse a saved Showdown replay JSON payload.",
    )
    replay.add_argument("match_id")
    replay.add_argument("payload", type=Path)
    replay.add_argument("--output", type=Path)
    return parser


def main() -> None:
    arguments = _parser().parse_args()
    if arguments.command == "pipeline-review":
        result = run_pipeline_review_op(arguments.dataset)
    elif arguments.command == "metagame-brief":
        result = run_metagame_brief_op(
            arguments.dataset,
            minimum_rating=arguments.minimum_rating,
            evidence_limit=arguments.evidence_limit,
        )
    else:
        payload = json.loads(arguments.payload.read_text(encoding="utf-8"))
        result = run_replay_intake_op(arguments.match_id, payload)
    _write_result(result, arguments.output)

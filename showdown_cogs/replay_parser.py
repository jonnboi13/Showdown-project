"""Network-free Cog boundary around the replay parser."""

from __future__ import annotations

from showdown_pipeline.parser import parse_replay_payload
from showdown_pipeline.schema import RECORD_SCHEMA_VERSION


def run_replay_parser_cog(match_id: str, payload: dict) -> dict:
    """Convert one Showdown payload into JSON-friendly team records."""
    records = parse_replay_payload(match_id, payload)
    return {
        "match_id": match_id,
        "record_schema_version": RECORD_SCHEMA_VERSION,
        "team_record_count": records.height,
        "team_records": records.to_dicts(),
    }

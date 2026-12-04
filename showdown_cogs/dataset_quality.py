"""Deterministic health report for a consolidated Showdown dataset."""

from __future__ import annotations

from pathlib import Path

import polars as pl

from showdown_pipeline.schema import RECORD_SCHEMA_VERSION, TEAM_RECORD_SCHEMA


def _check(name: str, status: str, detail: str) -> dict[str, str]:
    return {"name": name, "status": status, "detail": detail}


def _overall_status(checks: list[dict[str, str]]) -> str:
    statuses = {check["status"] for check in checks}
    if "fail" in statuses:
        return "fail"
    if "warn" in statuses:
        return "warn"
    return "pass"


def run_dataset_quality_cog(dataset_path: Path | str) -> dict:
    """Inspect schema, pairing, versions, and coverage without changing data."""
    source = Path(dataset_path)
    if not source.exists():
        raise FileNotFoundError(f"Dataset does not exist: {source}")

    records = pl.scan_parquet(source)
    schema = records.collect_schema()
    expected_columns = set(TEAM_RECORD_SCHEMA)
    actual_columns = set(schema.names())
    missing_columns = sorted(expected_columns - actual_columns)
    extra_columns = sorted(actual_columns - expected_columns)
    checks = [
        _check(
            "required_columns",
            "fail" if missing_columns else "pass",
            (
                f"Missing columns: {', '.join(missing_columns)}"
                if missing_columns
                else f"All {len(expected_columns)} required columns are present."
            ),
        )
    ]

    report = {
        "dataset_path": str(source.resolve()),
        "record_schema_version": RECORD_SCHEMA_VERSION,
        "columns": schema.names(),
        "missing_columns": missing_columns,
        "extra_columns": extra_columns,
        "checks": checks,
    }
    if missing_columns:
        report["status"] = "fail"
        return report

    summary = (
        records.select([
            pl.len().alias("team_records"),
            pl.col("match_id").n_unique().alias("matches"),
            pl.struct(["match_id", "player"])
            .n_unique()
            .alias("unique_match_player_records"),
            pl.col("rating").is_null().sum().alias("missing_ratings"),
            pl.col("uploadtime").min().alias("first_upload"),
            pl.col("uploadtime").max().alias("last_upload"),
        ])
        .collect()
        .row(0, named=True)
    )
    match_health = (
        records.group_by("match_id")
        .agg([
            pl.len().alias("team_records"),
            pl.col("won").fill_null(False).sum().alias("winner_records"),
            pl.col("schema_version").min().alias("minimum_schema_version"),
        ])
        .select([
            (pl.col("team_records") != 2).sum().alias("unpaired_matches"),
            (pl.col("winner_records") != 1).sum().alias("non_single_winner_matches"),
            (pl.col("minimum_schema_version") < RECORD_SCHEMA_VERSION)
            .sum()
            .alias("legacy_matches"),
        ])
        .collect()
        .row(0, named=True)
    )
    schema_versions = {
        str(row["schema_version"]): row["team_records"]
        for row in (
            records.group_by("schema_version")
            .agg(pl.len().alias("team_records"))
            .sort("schema_version")
            .collect()
            .to_dicts()
        )
    }
    formats = {
        str(row["format"]): row["team_records"]
        for row in (
            records.group_by("format")
            .agg(pl.len().alias("team_records"))
            .sort("format")
            .collect()
            .to_dicts()
        )
    }

    duplicate_records = (
        summary["team_records"] - summary["unique_match_player_records"]
    )
    checks.extend([
        _check(
            "records_present",
            "pass" if summary["team_records"] else "fail",
            f"Found {summary['team_records']:,} team records.",
        ),
        _check(
            "two_records_per_match",
            "pass" if not match_health["unpaired_matches"] else "fail",
            f"{match_health['unpaired_matches']:,} matches do not have exactly two rows.",
        ),
        _check(
            "unique_team_records",
            "pass" if not duplicate_records else "fail",
            f"Found {duplicate_records:,} duplicate match-player rows.",
        ),
        _check(
            "current_schema",
            "pass" if not match_health["legacy_matches"] else "warn",
            f"{match_health['legacy_matches']:,} matches still use a legacy schema.",
        ),
        _check(
            "ratings_available",
            "pass" if not summary["missing_ratings"] else "warn",
            f"{summary['missing_ratings']:,} team records have no rating.",
        ),
        _check(
            "single_winner_record",
            "pass" if not match_health["non_single_winner_matches"] else "warn",
            (
                f"{match_health['non_single_winner_matches']:,} matches do not have "
                "exactly one winning team row."
            ),
        ),
    ])
    report.update({
        "status": _overall_status(checks),
        "summary": {
            **summary,
            **match_health,
            "duplicate_match_player_records": duplicate_records,
            "schema_versions": schema_versions,
            "formats": formats,
        },
    })
    return report

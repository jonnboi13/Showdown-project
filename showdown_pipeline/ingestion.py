"""Incremental ingestion and resumable schema enrichment for replay batches."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import polars as pl
import requests

from showdown_app.config import TIERS
from showdown_pipeline.parser import fetch_and_parse_replay
from showdown_pipeline.schema import RECORD_SCHEMA_VERSION, coerce_team_records


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_ROOT = PROJECT_ROOT / "data"


def manifest_path(tier: str) -> Path:
    directory = DATA_ROOT / "manifests"
    directory.mkdir(parents=True, exist_ok=True)
    return directory / f"{tier}_manifest.json"


def load_manifest(tier: str) -> dict:
    path = manifest_path(tier)
    if path.exists():
        with path.open("r", encoding="utf-8") as source:
            manifest = json.load(source)
    else:
        manifest = {
            "total_matches": 0,
            "oldest_timestamp": None,
            "file_mappings": {},
        }

    manifest.setdefault("manifest_schema_version", 2)
    manifest.setdefault("record_schema_version", 1)
    manifest.setdefault("batch_schema_versions", {})
    manifest.setdefault("enrichment_failures", {})
    return manifest


def save_manifest(tier: str, manifest: dict) -> None:
    manifest["manifest_schema_version"] = 2
    manifest["record_schema_version"] = RECORD_SCHEMA_VERSION
    manifest["last_updated"] = int(time.time())
    manifest["total_matches"] = len(manifest["file_mappings"])
    destination = manifest_path(tier)
    temporary_path = destination.with_suffix(".pending.json")
    try:
        temporary_path.write_text(
            json.dumps(manifest, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        temporary_path.replace(destination)
    finally:
        temporary_path.unlink(missing_ok=True)


def fetch_match_ids(
    tier: str,
    before: int | None,
    session: requests.Session,
) -> tuple[list[str], int | None]:
    params = {"format": tier}
    if before:
        params["before"] = str(before)
    response = session.get(
        "https://replay.pokemonshowdown.com/search.json",
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    matches = response.json()
    if not matches:
        return [], None
    return [match["id"] for match in matches], matches[-1]["uploadtime"]


def _atomic_write_parquet(frame: pl.DataFrame, destination: Path) -> None:
    temporary_path = destination.with_suffix(".pending.parquet")
    try:
        frame.write_parquet(temporary_path, compression="zstd")
        temporary_path.replace(destination)
    finally:
        temporary_path.unlink(missing_ok=True)


def save_batch(
    tier: str,
    frames: list[pl.DataFrame],
    match_ids: list[str],
    manifest: dict,
) -> None:
    batch_directory = DATA_ROOT / "raw_batches" / tier
    batch_directory.mkdir(parents=True, exist_ok=True)
    file_name = f"{tier}_batch_{time.time_ns()}.parquet"
    file_path = batch_directory / file_name
    combined = coerce_team_records(pl.concat(frames, how="vertical_relaxed"))
    _atomic_write_parquet(combined, file_path)

    for match_id in match_ids:
        manifest["file_mappings"][match_id] = file_name
    manifest["batch_schema_versions"][file_name] = RECORD_SCHEMA_VERSION
    batch_oldest = combined.select(pl.col("uploadtime").min()).item()
    current_oldest = manifest.get("oldest_timestamp")
    if current_oldest is None or batch_oldest < current_oldest:
        manifest["oldest_timestamp"] = int(batch_oldest)
    save_manifest(tier, manifest)


def ingest_tier(
    tier: str,
    max_pages: int = 100,
    request_delay: float = 0.2,
) -> int:
    manifest = load_manifest(tier)
    mappings = manifest["file_mappings"]
    session = requests.Session()
    before: int | None = None
    ingested = 0

    print(f"[{tier}] starting with {len(mappings):,} matches")
    for page in range(1, max_pages + 1):
        match_ids, oldest_in_page = fetch_match_ids(tier, before, session)
        if not match_ids:
            break

        new_ids = [match_id for match_id in match_ids if match_id not in mappings]
        if not new_ids:
            print(f"[{tier}] reached known data on page {page}")
            break

        frames: list[pl.DataFrame] = []
        saved_ids: list[str] = []
        for match_id in new_ids:
            try:
                frames.append(fetch_and_parse_replay(match_id, session))
                saved_ids.append(match_id)
            except (requests.RequestException, KeyError, ValueError) as exc:
                print(f"[{tier}] skipped {match_id}: {exc}")
            time.sleep(request_delay)

        if frames:
            save_batch(tier, frames, saved_ids, manifest)
            ingested += len(saved_ids)
            print(f"[{tier}] page {page}: saved {len(saved_ids):,}")

        if len(new_ids) < len(match_ids):
            break
        before = oldest_in_page
        if before is None:
            break

    print(f"[{tier}] incremental complete: {ingested:,} new matches")
    return ingested


def _matches_for_batch(manifest: dict, file_name: str) -> list[str]:
    return sorted(
        match_id
        for match_id, mapped_file in manifest["file_mappings"].items()
        if mapped_file == file_name
    )


def _enriched_match_ids(frame: pl.DataFrame) -> set[str]:
    """Return replay IDs whose two team rows have the current schema."""
    frame = coerce_team_records(frame)
    if frame.is_empty():
        return set()
    return set(
        frame.filter(pl.col("schema_version") >= RECORD_SCHEMA_VERSION)
        .group_by("match_id")
        .agg(pl.len().alias("row_count"))
        .filter(pl.col("row_count") == 2)
        .get_column("match_id")
        .to_list()
    )


def _replace_match_rows(
    frame: pl.DataFrame,
    match_id: str,
    enriched: pl.DataFrame,
) -> pl.DataFrame:
    """Replace one replay's legacy rows with its parsed current-schema rows."""
    remaining = frame.filter(pl.col("match_id") != match_id)
    return coerce_team_records(pl.concat([remaining, enriched], how="vertical_relaxed"))


def enrich_existing_batches(
    tier: str,
    max_batches: int = 10,
    request_delay: float = 0.2,
    progress_interval: int = 500,
    match_id: str | None = None,
) -> int:
    """Resume replay-level enrichment from the GitHub Release working copy.

    Each successful replay is written atomically into its batch immediately.
    Failed replay IDs and errors are persisted in the manifest, so an
    interrupted run can resume without refetching completed replays.
    """
    manifest = load_manifest(tier)
    batch_versions = manifest["batch_schema_versions"]
    failures = manifest["enrichment_failures"]
    batch_directory = DATA_ROOT / "raw_batches" / tier
    all_batches = sorted(set(manifest["file_mappings"].values()))
    if match_id is not None:
        mapped_file = manifest["file_mappings"].get(match_id)
        if mapped_file is None:
            print(f"[{tier}] match not found in release manifest: {match_id}")
            return 0
        all_batches = [mapped_file]
    pending_batches = [
        file_name
        for file_name in all_batches
        if int(batch_versions.get(file_name, 1)) < RECORD_SCHEMA_VERSION
    ]
    selected_batches = pending_batches[:max_batches]
    session = requests.Session()
    completed = 0

    print(
        f"[{tier}] enrichment: {len(pending_batches):,} legacy batches pending"
    )
    processed_matches = 0
    consecutive_failures = 0
    for position, file_name in enumerate(selected_batches, start=1):
        match_ids = _matches_for_batch(manifest, file_name)
        file_path = batch_directory / file_name
        if not match_ids or not file_path.exists():
            print(f"[{tier}] cannot enrich {file_name}: batch or mappings missing")
            continue

        current = coerce_team_records(pl.read_parquet(file_path))
        enriched_ids = _enriched_match_ids(current)
        unresolved = [
            current_match_id
            for current_match_id in match_ids
            if current_match_id not in enriched_ids
            and (match_id is None or current_match_id == match_id)
        ]
        batch_failures = failures.setdefault(file_name, {})

        for current_match_id in unresolved:
            try:
                enriched = fetch_and_parse_replay(current_match_id, session)
                actual_ids = set(enriched.get_column("match_id").unique())
                if actual_ids != {current_match_id} or enriched.height != 2:
                    raise ValueError("replay did not produce exactly two team rows")
                current = _replace_match_rows(current, current_match_id, enriched)
                _atomic_write_parquet(current, file_path)
                batch_failures.pop(current_match_id, None)
                consecutive_failures = 0
                processed_matches += 1
                if processed_matches % progress_interval == 0:
                    print(f"[{tier}] enrichment progress: {processed_matches:,} replays")
            except (requests.RequestException, KeyError, ValueError) as exc:
                batch_failures[current_match_id] = str(exc)
                consecutive_failures += 1
                print(f"[{tier}] enrichment fetch failed for {current_match_id}: {exc}")
                if consecutive_failures >= 5:
                    print(
                        f"[{tier}] stopping after {consecutive_failures} consecutive failures; "
                        "rerun will resume from the last checkpoint"
                    )
                    save_manifest(tier, manifest)
                    return completed
            save_manifest(tier, manifest)
            time.sleep(request_delay)

        current = pl.read_parquet(file_path)
        remaining = set(match_ids) - _enriched_match_ids(current)
        if remaining:
            batch_versions[file_name] = min(
                int(batch_versions.get(file_name, 1)), RECORD_SCHEMA_VERSION - 1
            )
            save_manifest(tier, manifest)
            print(
                f"[{tier}] checkpointed {file_name}; "
                f"{len(remaining):,} replay(s) still need enrichment"
            )
            continue

        batch_versions[file_name] = RECORD_SCHEMA_VERSION
        failures.pop(file_name, None)
        save_manifest(tier, manifest)
        completed += 1
        print(
            f"[{tier}] enriched batch {position}/{len(selected_batches)}: "
            f"{file_name} ({len(match_ids):,} matches)"
        )

    print(f"[{tier}] enrichment complete: {completed:,} batches upgraded")
    return completed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tier",
        choices=[*TIERS, "all"],
        default="all",
    )
    parser.add_argument(
        "--mode",
        choices=["incremental", "enrich", "both"],
        default="incremental",
        help="Ingest new replays, upgrade legacy batches, or do both.",
    )
    parser.add_argument("--max-pages", type=int, default=100)
    parser.add_argument("--max-enrichment-batches", type=int, default=10)
    parser.add_argument("--request-delay", type=float, default=0.2)
    parser.add_argument("--progress-interval", type=int, default=500)
    parser.add_argument("--match-id", help="Retry one replay from the release manifest.")
    arguments = parser.parse_args()
    selected_tiers = list(TIERS) if arguments.tier == "all" else [arguments.tier]

    for tier in selected_tiers:
        if arguments.mode in {"enrich", "both"}:
            enrich_existing_batches(
                tier,
                max_batches=arguments.max_enrichment_batches,
                request_delay=arguments.request_delay,
                progress_interval=arguments.progress_interval,
                match_id=arguments.match_id,
            )
        if arguments.mode in {"incremental", "both"}:
            ingest_tier(
                tier,
                max_pages=arguments.max_pages,
                request_delay=arguments.request_delay,
            )

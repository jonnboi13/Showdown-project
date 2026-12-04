import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import polars as pl
import requests

from showdown_app import data_source
from showdown_app.data_source import (
    _consolidate_parquet,
    _remove_old_cache_directories,
)
from showdown_pipeline.schema import coerce_team_records


class DataSourceSchemaTests(unittest.TestCase):
    def test_consolidates_legacy_and_enriched_batches(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            legacy = pl.DataFrame({
                "match_id": ["old", "old"],
                "format": ["gen9ou", "gen9ou"],
                "rating": pl.Series([1500, 1500], dtype=pl.Int32),
                "player": ["A", "B"],
                "won": [True, False],
                "turns": pl.Series([10, 10], dtype=pl.Int32),
                "pokemon": [["Pikachu"], ["Raichu"]],
                "uploadtime": pl.Series([1, 1], dtype=pl.Int32),
            })
            enriched = coerce_team_records(pl.DataFrame({
                "schema_version": [2, 2],
                "match_id": ["new", "new"],
                "format": ["gen9ou", "gen9ou"],
                "rating": [1600, 1600],
                "player": ["C", "D"],
                "won": [True, False],
                "turns": [12, 12],
                "pokemon": [["Pikachu"], ["Raichu"]],
                "uploadtime": [2, 2],
                "first_ko_turn": [3, 3],
                "first_ko_player": ["C", "C"],
                "first_ko_victim": ["Raichu", "Raichu"],
                "first_ko_tied": [False, False],
                "got_first_ko": [True, False],
                "total_faints": [2, 2],
            }))
            legacy.write_parquet(root / "legacy.parquet")
            enriched.write_parquet(root / "enriched.parquet")
            destination = root / "consolidated.parquet"

            records, matches = _consolidate_parquet(root, destination)
            result = pl.read_parquet(destination).sort("match_id")

            self.assertEqual(records, 4)
            self.assertEqual(matches, 2)
            self.assertEqual(result["schema_version"].to_list(), [2, 2, 1, 1])
            self.assertEqual(result.schema["turns"], pl.Int64)
            self.assertEqual(result.schema["uploadtime"], pl.Int64)
            legacy_rows = result.filter(pl.col("match_id") == "old")
            self.assertEqual(legacy_rows["got_first_ko"].to_list(), [None, None])

    def test_cache_cleanup_preserves_active_staging_directories(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            cache_root = Path(temporary_directory)
            current_cache = cache_root / "current-assets"
            old_cache = cache_root / "old-assets"
            active_staging = cache_root / ".gen9ou-active"
            current_cache.mkdir()
            old_cache.mkdir()
            active_staging.mkdir()

            _remove_old_cache_directories(cache_root, current_cache)

            self.assertTrue(current_cache.exists())
            self.assertTrue(active_staging.exists())
            self.assertFalse(old_cache.exists())

    def test_release_request_failure_uses_latest_validated_cache(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            cache_root = Path(temporary_directory)
            completed_cache = cache_root / "v1.0.0" / "gen9ou" / "asset-pair"
            completed_cache.mkdir(parents=True)
            (completed_cache / "dataset.parquet").touch()
            (completed_cache / "manifest.json").write_text("{}", encoding="utf-8")
            (completed_cache / "source.json").write_text(
                json.dumps({
                    "remote_match_count": 100,
                    "actual_match_count": 99,
                    "record_count": 198,
                    "integrity_gap": 1,
                    "release_updated_at": "2026-11-04T00:00:00Z",
                    "release_url": "https://example.com/release",
                    "archive_asset_id": 123,
                    "archive_digest": "sha256:test",
                }),
                encoding="utf-8",
            )

            with (
                patch.object(data_source, "CACHE_ROOT", cache_root),
                patch.object(
                    data_source,
                    "fetch_release_metadata",
                    side_effect=requests.HTTPError("rate limited"),
                ),
            ):
                dataset = data_source.ensure_tier_dataset("gen9ou")

            self.assertEqual(dataset.actual_match_count, 99)
            self.assertEqual(dataset.release_check_status, "cached-fallback")


if __name__ == "__main__":
    unittest.main()

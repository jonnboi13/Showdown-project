import tempfile
import unittest
from pathlib import Path

import polars as pl

import showdown_meta_lab
from showdown_cogs import run_dataset_quality_cog, run_replay_parser_cog
from showdown_ops import run_metagame_brief_op, run_pipeline_review_op
from showdown_pipeline.schema import coerce_team_records


def sample_dataset(path: Path) -> None:
    records = []
    for match_id, players, winner, uploadtime, first_ko_player in [
        ("m1", ("Alice", "Bob"), "Alice", 1_700_000_000, "Alice"),
        ("m2", ("Carol", "Dave"), "Dave", 1_700_604_800, "Carol"),
    ]:
        for player in players:
            records.append({
                "schema_version": 3,
                "match_id": match_id,
                "format": "gen9ou",
                "rating": 1600,
                "player": player,
                "won": player == winner,
                "turns": 20,
                "pokemon": ["Great Tusk" if player == players[0] else "Dragapult"],
                "moves": [],
                "uploadtime": uploadtime,
                "first_ko_turn": 5,
                "first_ko_player": first_ko_player,
                "first_ko_victim": "Dragapult",
                "first_ko_tied": False,
                "got_first_ko": player == first_ko_player,
                "total_faints": 4,
            })
    coerce_team_records(pl.DataFrame(records)).write_parquet(path)


class CogLibraryTests(unittest.TestCase):
    def test_dataset_quality_reports_a_healthy_dataset(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            dataset_path = Path(temporary_directory) / "dataset.parquet"
            sample_dataset(dataset_path)

            report = run_dataset_quality_cog(dataset_path)

            self.assertEqual(report["status"], "pass")
            self.assertEqual(report["summary"]["matches"], 2)
            self.assertEqual(report["summary"]["team_records"], 4)
            self.assertEqual(report["summary"]["unpaired_matches"], 0)

    def test_pipeline_review_surfaces_invalid_match_pairing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            dataset_path = Path(temporary_directory) / "dataset.parquet"
            sample_dataset(dataset_path)
            frame = pl.read_parquet(dataset_path).head(3)
            frame.write_parquet(dataset_path)

            result = run_pipeline_review_op(dataset_path)

            self.assertEqual(result["report"]["status"], "fail")
            self.assertEqual(result["report"]["summary"]["unpaired_matches"], 1)
            self.assertFalse(result["ai_provider_required"])

    def test_metagame_op_composes_facts_quality_and_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            dataset_path = Path(temporary_directory) / "dataset.parquet"
            sample_dataset(dataset_path)

            result = run_metagame_brief_op(dataset_path, minimum_rating=1500)

            self.assertEqual(result["op"], "metagame-brief")
            self.assertEqual(result["facts"]["summary"]["total_matches"], 2)
            self.assertEqual(result["pipeline_review"]["status"], "pass")
            self.assertIn("first_ko_evidence", result)

    def test_replay_parser_cog_returns_two_json_friendly_rows(self) -> None:
        payload = {
            "format": "gen9ou",
            "rating": 1600,
            "uploadtime": 1_700_000_000,
            "log": "\n".join([
                "|player|p1|Alice|",
                "|player|p2|Bob|",
                "|turn|4",
                "|faint|p2a: Pikachu",
                "|win|Alice",
            ]),
        }

        result = run_replay_parser_cog("gen9ou-test", payload)

        self.assertEqual(result["team_record_count"], 2)
        self.assertEqual(result["team_records"][0]["schema_version"], 3)

    def test_public_package_exposes_cogs_and_ops(self) -> None:
        self.assertTrue(callable(showdown_meta_lab.run_dataset_quality_cog))
        self.assertTrue(callable(showdown_meta_lab.run_metagame_brief_op))
        self.assertTrue(callable(showdown_meta_lab.run_team_strategy_cog))


if __name__ == "__main__":
    unittest.main()

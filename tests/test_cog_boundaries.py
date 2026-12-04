import tempfile
import unittest
from pathlib import Path

import polars as pl

from showdown_cogs import run_metagame_facts_cog


class CogBoundaryTests(unittest.TestCase):
    def test_metagame_facts_cog_returns_structured_facts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            dataset_path = Path(temporary_directory) / "dataset.parquet"
            pl.DataFrame([
                {
                    "match_id": "m1",
                    "format": "gen9ou",
                    "rating": 1600,
                    "player": "Alice",
                    "won": True,
                    "turns": 20,
                    "pokemon": ["Great Tusk"],
                    "uploadtime": 1_700_000_000 - (10 * 24 * 60 * 60),
                },
                {
                    "match_id": "m1",
                    "format": "gen9ou",
                    "rating": 1580,
                    "player": "Bob",
                    "won": False,
                    "turns": 20,
                    "pokemon": ["Dragapult"],
                    "uploadtime": 1_700_000_000 - (10 * 24 * 60 * 60),
                },
                {
                    "match_id": "m2",
                    "format": "gen9ou",
                    "rating": 1600,
                    "player": "Carol",
                    "won": True,
                    "turns": 18,
                    "pokemon": ["Great Tusk"],
                    "uploadtime": 1_700_000_000,
                },
                {
                    "match_id": "m2",
                    "format": "gen9ou",
                    "rating": 1580,
                    "player": "Dave",
                    "won": False,
                    "turns": 18,
                    "pokemon": ["Dragapult"],
                    "uploadtime": 1_700_000_000,
                },
            ]).write_parquet(dataset_path)

            facts = run_metagame_facts_cog(dataset_path, minimum_rating=1500)

            self.assertEqual(facts["summary"]["total_matches"], 2)
            self.assertIn("first_ko", facts)
            self.assertIn("usage_movers", facts)


if __name__ == "__main__":
    unittest.main()

import tempfile
import unittest
from pathlib import Path

import polars as pl

from showdown_app.analytics import (
    compute_first_ko_conversion_by_strategy_and_turn,
    compute_first_ko_by_rating,
    compute_first_ko_by_strategy,
    compute_first_ko_by_turn,
    compute_first_ko_summary,
    compute_recovery_by_strategy_and_turn,
    get_first_ko_matches,
)
from showdown_pipeline.schema import coerce_team_records


class FirstKoAnalysisTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.dataset_path = Path(self.temporary_directory.name) / "dataset.parquet"
        records = []
        for match_id, winner, getter, first_turn in [
            ("m1", "Alice", "Alice", 4),
            ("m2", "Dave", "Carol", 14),
        ]:
            players = ("Alice", "Bob") if match_id == "m1" else ("Carol", "Dave")
            for player in players:
                rating = {"Carol": 1400, "Dave": 1800}.get(player, 1600)
                records.append({
                    "schema_version": 2,
                    "match_id": match_id,
                    "format": "gen9ou",
                    "rating": rating,
                    "player": player,
                    "won": player == winner,
                    "turns": 24,
                    "pokemon": ["Great Tusk"],
                    "uploadtime": 1_700_000_000,
                    "first_ko_turn": first_turn,
                    "first_ko_player": getter,
                    "first_ko_victim": "Dragapult",
                    "first_ko_tied": False,
                    "got_first_ko": player == getter,
                    "total_faints": 4,
                })

        for player in ("Eve", "Frank"):
            records.append({
                "schema_version": 2,
                "match_id": "m3",
                "format": "gen9ou",
                "rating": 1600,
                "player": player,
                "won": player == "Eve",
                "turns": 10,
                "pokemon": ["Kingambit"],
                "uploadtime": 1_700_000_000,
                "first_ko_turn": 10,
                "first_ko_player": None,
                "first_ko_victim": None,
                "first_ko_tied": True,
                "got_first_ko": None,
                "total_faints": 2,
            })

        coerce_team_records(pl.DataFrame(records)).write_parquet(self.dataset_path)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_summary_uses_one_first_ko_getter_per_eligible_match(self) -> None:
        summary = compute_first_ko_summary(self.dataset_path, min_rating=1500)

        self.assertEqual(summary["total_matches"], 3)
        self.assertEqual(summary["enriched_matches"], 3)
        self.assertEqual(summary["unambiguous_matches"], 2)
        self.assertEqual(summary["tied_matches"], 1)
        self.assertEqual(summary["first_ko_wins"], 1)
        self.assertAlmostEqual(summary["first_ko_win_rate"], 0.5)
        self.assertLess(summary["first_ko_win_rate_low"], 0.5)
        self.assertGreater(summary["first_ko_win_rate_high"], 0.5)
        self.assertEqual(summary["lift_over_even_pct_points"], 0.0)
        self.assertAlmostEqual(summary["coverage_pct"], 66.67)

    def test_turn_bands_preserve_first_ko_outcomes(self) -> None:
        by_turn = compute_first_ko_by_turn(self.dataset_path, min_rating=1500)

        self.assertEqual(by_turn["turn_band"].to_list(), ["Turns 1–5", "Turns 11–20"])
        self.assertEqual(by_turn["matches"].to_list(), [1, 1])
        self.assertEqual(by_turn["first_ko_win_rate"].to_list(), [1.0, 0.0])

    def test_rating_bands_use_only_the_credited_side(self) -> None:
        by_rating = compute_first_ko_by_rating(self.dataset_path, min_rating=1500)

        self.assertEqual(by_rating["rating_band"].to_list(), ["1,600–1,799"])
        self.assertEqual(by_rating["matches"].to_list(), [2])
        self.assertEqual(by_rating["first_ko_wins"].to_list(), [1])
        self.assertEqual(by_rating["first_ko_win_rate"].to_list(), [0.5])

    def test_strategy_turn_breakdowns_separate_conversion_and_recovery(self) -> None:
        conversion = compute_first_ko_conversion_by_strategy_and_turn(
            self.dataset_path,
            min_rating=1500,
        )
        recovery = compute_recovery_by_strategy_and_turn(
            self.dataset_path,
            min_rating=1500,
        )

        self.assertEqual(conversion["matches"].sum(), 2)
        self.assertEqual(conversion["wins"].sum(), 1)
        self.assertEqual(recovery["matches"].sum(), 2)
        self.assertEqual(recovery["wins"].sum(), 1)
        self.assertEqual(conversion["turn_band"].to_list(), ["Turns 21–30"])

    def test_evidence_rows_link_one_record_per_eligible_match(self) -> None:
        evidence = get_first_ko_matches(self.dataset_path, min_rating=1500)

        self.assertEqual(evidence.height, 2)
        self.assertEqual(set(evidence["match_id"].to_list()), {"m1", "m2"})
        self.assertEqual(
            set(evidence["first_ko_player"].to_list()), {"Alice", "Carol"}
        )
        self.assertEqual(set(evidence["first_ko_won"].to_list()), {True, False})

    def test_strategy_breakdown_keeps_both_sides_and_move_coverage(self) -> None:
        strategy_path = Path(self.temporary_directory.name) / "strategy.parquet"
        rosters = {
            "Rush": [
                "Deoxys-Speed",
                "Iron Valiant",
                "Kingambit",
                "Dragonite",
                "Gholdengo",
                "Roaring Moon",
            ],
            "Defense": [
                "Blissey",
                "Dondozo",
                "Clodsire",
                "Corviknight",
                "Alomomola",
                "Gliscor",
            ],
            "Bulky": [
                "Great Tusk",
                "Landorus-Therian",
                "Dragapult",
                "Kingambit",
                "Ogerpon-Wellspring",
                "Raging Bolt",
            ],
            "Balance": [
                "Slowking",
                "Ting-Lu",
                "Clefable",
                "Dragapult",
                "Kingambit",
                "Gholdengo",
            ],
        }
        move_sets = {
            "Rush": [
                "Deoxys-Speed :: Reflect",
                "Deoxys-Speed :: Light Screen",
                "Dragonite :: Dragon Dance",
            ],
            "Defense": [
                "Blissey :: Soft-Boiled",
                "Dondozo :: Rest",
                "Clodsire :: Recover",
            ],
            "Bulky": [],
            "Balance": [],
        }
        records = []
        for match_id, players, winner, getter in [
            ("s1", ("Rush", "Defense"), "Rush", "Rush"),
            ("s2", ("Bulky", "Balance"), "Bulky", "Balance"),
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
                    "pokemon": rosters[player],
                    "moves": move_sets[player],
                    "uploadtime": 1_700_000_000,
                    "first_ko_turn": 5,
                    "first_ko_player": getter,
                    "first_ko_victim": "Dragapult",
                    "first_ko_tied": False,
                    "got_first_ko": player == getter,
                    "total_faints": 4,
                })
        coerce_team_records(pl.DataFrame(records)).write_parquet(strategy_path)

        breakdown = compute_first_ko_by_strategy(strategy_path, min_rating=1500)

        self.assertEqual(breakdown["team_sides"].sum(), 4)
        self.assertEqual(breakdown["first_ko_teams"].sum(), 2)
        self.assertEqual(breakdown["move_evidence_teams"].sum(), 2)
        self.assertEqual(
            set(breakdown["strategy"].to_list()),
            {"Rush offense", "Bulky offense", "Balanced", "Strong defense"},
        )


if __name__ == "__main__":
    unittest.main()

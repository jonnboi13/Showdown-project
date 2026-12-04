import unittest

from showdown_cogs import run_team_strategy_cog
from showdown_pipeline.strategy import classify_team_strategy


class TeamStrategyTests(unittest.TestCase):
    def test_screens_and_attackers_are_rush_offense(self) -> None:
        strategy = classify_team_strategy(
            [
                "Deoxys-Speed",
                "Iron Valiant",
                "Kingambit",
                "Dragonite",
                "Gholdengo",
                "Roaring Moon",
            ],
            [
                "Deoxys-Speed :: Reflect",
                "Deoxys-Speed :: Light Screen",
                "Dragonite :: Dragon Dance",
            ],
        )

        self.assertEqual(strategy.key, "rush")
        self.assertIn("Screens / veil", strategy.tags)
        self.assertEqual(strategy.basis, "Roster + observed moves")

    def test_wall_core_is_strong_defense(self) -> None:
        strategy = classify_team_strategy(
            ["Blissey", "Dondozo", "Clodsire", "Corviknight", "Alomomola", "Gliscor"],
            [
                "Blissey :: Soft-Boiled",
                "Dondozo :: Rest",
                "Clodsire :: Recover",
                "Corviknight :: Roost",
            ],
        )

        self.assertEqual(strategy.key, "strong_defense")
        self.assertEqual(strategy.technical_name, "Stall / Semi-stall")

    def test_weather_and_hazards_are_independent_tags(self) -> None:
        result = run_team_strategy_cog(
            [
                "Pelipper",
                "Barraskewda",
                "Great Tusk",
                "Glimmora",
                "Kingambit",
                "Iron Valiant",
            ],
            [
                "Glimmora :: Stealth Rock",
                "Glimmora :: Spikes",
                "Great Tusk :: Rapid Spin",
            ],
        )

        self.assertIn("Rain", result["tags"])
        self.assertIn("Hazards", result["tags"])
        self.assertIn("Hazard control", result["tags"])

    def test_partial_roster_uses_low_confidence_visible_team_inference(self) -> None:
        strategy = classify_team_strategy(["Great Tusk", "Kingambit"])

        self.assertEqual(strategy.key, "offense")
        self.assertEqual(strategy.confidence, "Low")
        self.assertEqual(strategy.roster_count, 2)
        self.assertFalse(strategy.roster_complete)

    def test_frequent_offensive_omissions_now_register_as_threats(self) -> None:
        strategy = classify_team_strategy(
            ["Scizor", "Lokix", "Ursaluna", "Blaziken", "Weavile", "Greninja"]
        )

        self.assertEqual(strategy.key, "rush")
        self.assertIn("Scizor", " ".join(strategy.evidence))

    def test_frequent_utility_moves_are_exposed_as_tags(self) -> None:
        strategy = classify_team_strategy(
            ["Ninetales-Alola", "Scizor", "Ursaluna", "Blaziken", "Weavile", "Greninja"],
            [
                "Ninetales-Alola :: Encore",
                "Ninetales-Alola :: Icy Wind",
                "Scizor :: Knock Off",
            ],
        )

        self.assertIn("Screens / veil", strategy.tags)
        self.assertIn("Disruption", strategy.tags)
        self.assertIn("Speed control", strategy.tags)


if __name__ == "__main__":
    unittest.main()

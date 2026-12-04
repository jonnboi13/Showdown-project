"""Deterministic, explainable team-strategy classification.

The classifier intentionally uses broad pace archetypes. Weather, screens,
hazard stacking, pivoting, and similar structures are emitted as independent
tags because they can appear on more than one kind of team.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Iterable


MOVE_SEPARATOR = " :: "

STRATEGY_ORDER = {
    "rush": 0,
    "offense": 1,
    "bulky_offense": 2,
    "balance": 3,
    "strong_defense": 4,
    "unclear": 5,
}

STRATEGY_LABELS = {
    "rush": "Rush offense",
    "offense": "Fast offense",
    "bulky_offense": "Bulky offense",
    "balance": "Balanced",
    "strong_defense": "Strong defense",
    "unclear": "Unclear",
}

STRATEGY_TECHNICAL_NAMES = {
    "rush": "Hyper Offense",
    "offense": "Offense",
    "bulky_offense": "Bulky Offense",
    "balance": "Balance",
    "strong_defense": "Stall / Semi-stall",
    "unclear": "Unclassified",
}

STRATEGY_DESCRIPTIONS = {
    "rush": (
        "Maximizes immediate pressure, setup, or screen/web support and accepts "
        "limited defensive switching room."
    ),
    "offense": (
        "Keeps momentum with several attacking threats but is less all-in than "
        "rush offense."
    ),
    "bulky_offense": (
        "Combines a small defensive backbone with several attackers or late-game "
        "win conditions."
    ),
    "balance": (
        "Uses multiple defensive answers alongside dedicated ways to make progress "
        "and finish games."
    ),
    "strong_defense": (
        "Prioritizes walls, recovery, status, and long-game resource management over "
        "immediate pressure."
    ),
    "unclear": (
        "The replay did not expose any Pokémon that could support a responsible label."
    ),
}

# These groups are deliberately conservative. Flexible Pokémon receive less
# defensive weight than species whose usual job is to absorb attacks repeatedly.
DEFENSIVE_ANCHORS = {
    "Alomomola",
    "Blissey",
    "Chansey",
    "Clodsire",
    "Corviknight",
    "Dondozo",
    "Mandibuzz",
    "Quagsire",
    "Skarmory",
    "Slowking",
    "Slowking-Galar",
    "Skeledirge",
    "Ting-Lu",
    "Toxapex",
    "Umbreon",
    "Wo-Chien",
}

BULKY_SUPPORT = {
    "Clefable",
    "Cresselia",
    "Garganacl",
    "Gliscor",
    "Goodra-Hisui",
    "Great Tusk",
    "Hatterene",
    "Heatran",
    "Hippowdon",
    "Hydrapple",
    "Iron Hands",
    "Iron Treads",
    "Landorus-Therian",
    "Moltres",
    "Pecharunt",
    "Primarina",
    "Rotom-Wash",
    "Sinistcha",
    "Tinkaton",
    "Torkoal",
    "Tornadus-Therian",
    "Tyranitar",
    "Weezing-Galar",
    "Zapdos",
}

OFFENSIVE_THREATS = {
    "Barraskewda",
    "Blaziken",
    "Ceruledge",
    "Cinderace",
    "Darkrai",
    "Deoxys-Speed",
    "Dragonite",
    "Dragapult",
    "Enamorus",
    "Excadrill",
    "Garchomp",
    "Gengar",
    "Gholdengo",
    "Glimmora",
    "Greninja",
    "Hawlucha",
    "Hoopa-Unbound",
    "Iron Crown",
    "Iron Moth",
    "Iron Valiant",
    "Kingambit",
    "Kommo-o",
    "Kyurem",
    "Latios",
    "Lokix",
    "Meowscarada",
    "Mimikyu",
    "Ogerpon",
    "Ogerpon-Cornerstone",
    "Ogerpon-Wellspring",
    "Pelipper",
    "Quaquaval",
    "Raging Bolt",
    "Ribombee",
    "Rillaboom",
    "Roaring Moon",
    "Samurott-Hisui",
    "Scizor",
    "Slither Wing",
    "Serperior",
    "Ursaluna",
    "Venusaur",
    "Volcanion",
    "Walking Wake",
    "Weavile",
    "Zamazenta",
    "Zarude",
    "Zoroark-Hisui",
}

# Structural leads and enablers do not receive wall or attack points by
# themselves. Their weather, screens, and web signals are represented as tags.
UTILITY_SUPPORT = {
    "Araquanid",
    "Grimmsnarl",
    "Indeedee",
    "Ninetales",
    "Ninetales-Alola",
}

RECOVERY_MOVES = {
    "Aqua Ring",
    "Heal Order",
    "Leech Seed",
    "Life Dew",
    "Milk Drink",
    "Moonlight",
    "Morning Sun",
    "Pain Split",
    "Recover",
    "Rest",
    "Roost",
    "Shore Up",
    "Slack Off",
    "Soft-Boiled",
    "Strength Sap",
    "Synthesis",
    "Wish",
}

DEFENSIVE_MOVES = {
    "Clear Smog",
    "Dragon Tail",
    "Glare",
    "Haze",
    "Nuzzle",
    "Protect",
    "Roar",
    "Salt Cure",
    "Spiky Shield",
    "Substitute",
    "Thunder Wave",
    "Toxic",
    "Will-O-Wisp",
    "Whirlwind",
}

SETUP_MOVES = {
    "Agility",
    "Belly Drum",
    "Bulk Up",
    "Calm Mind",
    "Clangorous Soul",
    "Coil",
    "Dragon Dance",
    "Growth",
    "Iron Defense",
    "Nasty Plot",
    "No Retreat",
    "Quiver Dance",
    "Shell Smash",
    "Shift Gear",
    "Swords Dance",
    "Tail Glow",
}

HAZARD_MOVES = {
    "Ceaseless Edge",
    "Spikes",
    "Stealth Rock",
    "Stone Axe",
    "Sticky Web",
    "Toxic Spikes",
}

PIVOT_MOVES = {
    "Chilly Reception",
    "Flip Turn",
    "Parting Shot",
    "Teleport",
    "U-turn",
    "Volt Switch",
}

REMOVAL_MOVES = {"Court Change", "Defog", "Mortal Spin", "Rapid Spin", "Tidy Up"}
SCREEN_MOVES = {"Aurora Veil", "Light Screen", "Reflect"}
TERRAIN_MOVES = {
    "Electric Terrain",
    "Grassy Terrain",
    "Misty Terrain",
    "Psychic Terrain",
}

DISRUPTION_MOVES = {
    "Encore",
    "Knock Off",
    "Switcheroo",
    "Taunt",
    "Trick",
}
PHAZING_MOVES = {"Circle Throw", "Dragon Tail", "Roar", "Whirlwind"}
SPEED_CONTROL_MOVES = {"Electroweb", "Glare", "Icy Wind", "Nuzzle", "Tailwind"}
SACRIFICE_SUPPORT_MOVES = {
    "Healing Wish",
    "Lunar Dance",
    "Memento",
    "Revival Blessing",
}
DELAYED_PRESSURE_MOVES = {"Future Sight"}
ANTI_RECOVERY_MOVES = {"Psychic Noise"}

KNOWN_HAZARD_SETTERS = {
    "Clodsire",
    "Deoxys-Speed",
    "Garchomp",
    "Glimmora",
    "Gliscor",
    "Meowscarada",
    "Samurott-Hisui",
    "Skarmory",
    "Ting-Lu",
}

KNOWN_PIVOTS = {
    "Alomomola",
    "Cinderace",
    "Corviknight",
    "Dragapult",
    "Landorus-Therian",
    "Meowscarada",
    "Moltres",
    "Ogerpon-Wellspring",
    "Rillaboom",
    "Rotom-Wash",
    "Slowking-Galar",
    "Tornadus-Therian",
    "Zapdos",
}


@dataclass(frozen=True)
class TeamStrategy:
    """One explainable strategy classification for a single team record."""

    key: str
    label: str
    technical_name: str
    description: str
    tags: tuple[str, ...]
    evidence: tuple[str, ...]
    basis: str
    confidence: str
    observed_move_count: int
    roster_count: int
    roster_complete: bool
    sort_order: int

    def to_dict(self) -> dict:
        return asdict(self)


def normalize_species_name(name: str) -> str:
    """Remove Showdown detail suffixes while preserving form names."""
    return re.sub(r"-\*$", "", name.split(",", maxsplit=1)[0]).strip()


def encode_observed_move(species: str, move: str) -> str:
    """Encode an observed species/move pair for the Parquet list column."""
    return f"{normalize_species_name(species)}{MOVE_SEPARATOR}{move.strip()}"


def _decoded_moves(tokens: Iterable[str] | None) -> dict[str, set[str]]:
    decoded: dict[str, set[str]] = {}
    for token in tokens or ():
        species, separator, move = str(token).partition(MOVE_SEPARATOR)
        if not separator:
            species, move = "Unknown", str(token)
        decoded.setdefault(normalize_species_name(species), set()).add(move.strip())
    return decoded


def observed_moves_by_species(
    tokens: Iterable[str] | None,
) -> dict[str, tuple[str, ...]]:
    """Return observed moves grouped by normalized species for display."""
    return {
        species: tuple(sorted(moves))
        for species, moves in sorted(_decoded_moves(tokens).items())
    }


def _species_using(
    observed: dict[str, set[str]],
    move_group: set[str],
) -> set[str]:
    return {
        species
        for species, moves in observed.items()
        if moves.intersection(move_group)
    }


def _strategy_tags(
    roster: set[str],
    observed: dict[str, set[str]],
    setup_species: set[str],
) -> tuple[str, ...]:
    all_moves = set().union(*observed.values()) if observed else set()
    tags: list[str] = []

    if "Pelipper" in roster or "Politoed" in roster or "Rain Dance" in all_moves:
        tags.append("Rain")
    if ({"Torkoal", "Ninetales"} & roster) or "Sunny Day" in all_moves:
        tags.append("Sun")
    if ({"Hippowdon", "Tyranitar"} & roster) or "Sandstorm" in all_moves:
        tags.append("Sand")
    if ({"Abomasnow", "Ninetales-Alola"} & roster) or "Snowscape" in all_moves:
        tags.append("Snow")
    if all_moves.intersection(SCREEN_MOVES) or {"Grimmsnarl", "Ninetales-Alola"} & roster:
        tags.append("Screens / veil")
    if "Sticky Web" in all_moves or {"Araquanid", "Ribombee"} & roster:
        tags.append("Webs")

    observed_hazard_species = _species_using(observed, HAZARD_MOVES)
    known_hazard_species = roster.intersection(KNOWN_HAZARD_SETTERS)
    if len(observed_hazard_species) >= 2 or len(known_hazard_species) >= 2:
        tags.append("Hazard stack")
    elif observed_hazard_species or known_hazard_species:
        tags.append("Hazards")

    pivot_species = _species_using(observed, PIVOT_MOVES)
    if len(pivot_species) >= 2 or len(roster.intersection(KNOWN_PIVOTS)) >= 3:
        tags.append("Pivot / VoltTurn")
    if all_moves.intersection(REMOVAL_MOVES):
        tags.append("Hazard control")
    if len(setup_species) >= 2:
        tags.append("Multiple setup threats")
    if "Trick Room" in all_moves:
        tags.append("Trick Room")
    if all_moves.intersection(TERRAIN_MOVES) or {"Indeedee", "Rillaboom"} & roster:
        tags.append("Terrain")
    if all_moves.intersection(DISRUPTION_MOVES):
        tags.append("Disruption")
    if all_moves.intersection(PHAZING_MOVES):
        tags.append("Phazing")
    if all_moves.intersection(SPEED_CONTROL_MOVES):
        tags.append("Speed control")
    if all_moves.intersection(SACRIFICE_SUPPORT_MOVES):
        tags.append("Sacrifice support")
    if all_moves.intersection(DELAYED_PRESSURE_MOVES):
        tags.append("Delayed pressure")
    if all_moves.intersection(ANTI_RECOVERY_MOVES):
        tags.append("Anti-recovery")
    return tuple(tags)


def classify_team_strategy(
    pokemon: Iterable[str] | None,
    moves: Iterable[str] | None = None,
) -> TeamStrategy:
    """Classify one team from its roster and the moves revealed in its replay.

    Replay moves are observations, not a complete imported set: a Pokémon may
    know moves that it never used. The returned basis and evidence make that
    limitation visible to downstream analyses.
    """
    normalized_roster = tuple(dict.fromkeys(
        normalize_species_name(name) for name in (pokemon or ()) if name
    ))
    roster = set(normalized_roster)
    observed = _decoded_moves(moves)
    observed_move_count = sum(len(move_names) for move_names in observed.values())

    anchors = roster.intersection(DEFENSIVE_ANCHORS)
    bulky = roster.intersection(BULKY_SUPPORT)
    threats = roster.intersection(OFFENSIVE_THREATS)
    utility_support = roster.intersection(UTILITY_SUPPORT)
    recovery_species = _species_using(observed, RECOVERY_MOVES)
    defensive_move_species = _species_using(observed, DEFENSIVE_MOVES)
    setup_species = _species_using(observed, SETUP_MOVES)
    all_moves = set().union(*observed.values()) if observed else set()

    wall_units = (
        len(anchors) * 2.0
        + len(bulky) * 0.8
        + len(recovery_species) * 0.9
        + len(defensive_move_species) * 0.35
    )
    attack_units = len(threats) * 1.2 + len(setup_species) * 1.1
    fast_support = bool(
        all_moves.intersection(SCREEN_MOVES | {"Sticky Web"})
        or {"Grimmsnarl", "Ninetales-Alola", "Ribombee"} & roster
    )

    if not normalized_roster:
        key = "unclear"
    elif (
        len(anchors) >= 3
        or len(recovery_species) >= 3
        or (wall_units >= 7.0 and attack_units < 4.0)
    ):
        key = "strong_defense"
    elif fast_support and wall_units < 3.0:
        key = "rush"
    elif attack_units >= 6.0 and wall_units < 2.8:
        key = "rush"
    elif (
        len(anchors) >= 2
        or (
            len(anchors) >= 1
            and len(bulky) >= 2
            and len(threats) <= 2
        )
        or (wall_units >= 5.0 and attack_units < 5.0)
    ):
        key = "balance"
    elif wall_units >= 1.5 and attack_units >= 2.2:
        key = "bulky_offense"
    else:
        key = "offense"

    tags = _strategy_tags(roster, observed, setup_species)
    evidence: list[str] = []
    if anchors:
        evidence.append(f"Defensive anchors: {', '.join(sorted(anchors))}")
    if bulky:
        evidence.append(f"Bulky support: {', '.join(sorted(bulky))}")
    if threats:
        evidence.append(f"Pressure threats: {', '.join(sorted(threats))}")
    if utility_support:
        evidence.append(f"Structural support: {', '.join(sorted(utility_support))}")
    if recovery_species:
        evidence.append(f"Recovery revealed by: {', '.join(sorted(recovery_species))}")
    if setup_species:
        evidence.append(f"Setup revealed by: {', '.join(sorted(setup_species))}")
    if tags:
        evidence.append(f"Structure tags: {', '.join(tags)}")
    if not evidence:
        evidence.append("No strong specialist signal; assigned from overall roster pace.")

    if len(normalized_roster) < 6:
        basis = (
            "Partial roster + observed moves"
            if observed_move_count
            else "Partial roster only"
        )
    else:
        basis = "Roster + observed moves" if observed_move_count else "Roster only"
    if key == "unclear" or len(normalized_roster) < 6:
        confidence = "Low"
    elif observed_move_count >= 6:
        confidence = "High"
    elif observed_move_count or len(normalized_roster) == 6:
        confidence = "Medium"
    else:
        confidence = "Low"

    return TeamStrategy(
        key=key,
        label=STRATEGY_LABELS[key],
        technical_name=STRATEGY_TECHNICAL_NAMES[key],
        description=STRATEGY_DESCRIPTIONS[key],
        tags=tags,
        evidence=tuple(evidence[:4]),
        basis=basis,
        confidence=confidence,
        observed_move_count=observed_move_count,
        roster_count=len(normalized_roster),
        roster_complete=len(normalized_roster) == 6,
        sort_order=STRATEGY_ORDER[key],
    )

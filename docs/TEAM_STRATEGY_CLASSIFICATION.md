---
layout: page
title: Team Strategy Classification
permalink: /reference/team-strategy-classification/
---

# Team strategy classification

## Purpose

The classifier adds an explainable team-strategy layer to the First-KO study.
It does not ask an LLM to guess a playstyle. The same roster and observed moves
always produce the same label, tags, confidence, and evidence.

The broad categories follow the vocabulary used by the current SV OU
[sample-team collection](https://www.smogon.com/forums/threads/sv-ou-sample-teams-new-samples-added-post-scl-and-olt.3712513/)
and the utility/offense/defense roles in the SV OU
[role compendium](https://www.smogon.com/forums/threads/sv-ou-role-compendium.3713852/).

## Primary pace categories

| App label | Competitive term | Operational idea |
|---|---|---|
| Rush offense | Hyper Offense | Many pressure or setup threats, often with screens or webs, and little defensive switching room. |
| Fast offense | Offense | Several attackers and momentum tools without the all-in structure of hyper offense. |
| Bulky offense | Bulky Offense | A small defensive backbone supporting several attackers or win conditions. |
| Balanced | Balance | Multiple defensive answers plus dedicated methods of making progress and closing a game. |
| Strong defense | Stall / Semi-stall | Walls, recovery, status, and long-game resource management dominate the structure. |
| Unclear | Unclassified | The replay exposed no Pokémon that could support a label. |

The label is based on counts of conservative defensive-anchor, bulky-support,
and offensive-threat groups. Observed recovery, defensive utility, setup,
screens, and webs adjust the roster signal. The exact constants and thresholds
live in `showdown_pipeline/strategy.py` so they are versioned and testable.

Partial rosters are classified from the Pokémon and moves that were visible,
but always receive `Low` confidence. Their label describes the visible evidence;
it is not a claim that unrevealed team members would preserve the same archetype.

## Exact score weights

| Evidence found on the visible team | Score contribution |
|---|---:|
| Each defensive anchor | +2.0 wall units |
| Each bulky-support Pokémon | +0.8 wall units |
| Each Pokémon observed using recovery | +0.9 wall units |
| Each Pokémon observed using defensive utility | +0.35 wall units |
| Each offensive threat | +1.2 attack units |
| Each Pokémon observed using a setup move | +1.1 attack units |

The classifier evaluates the following rules from top to bottom. The first
matching rule becomes the primary archetype.

| Archetype | Operational rule |
|---|---|
| Strong defense | At least 3 defensive anchors; at least 3 observed recovery users; or wall score ≥7 with attack score <4. |
| Rush offense | Screens or webs with wall score <3; or attack score ≥6 with wall score <2.8. |
| Balanced | At least 2 anchors; 1 anchor plus at least 2 bulky-support Pokémon and no more than 2 threats; or wall score ≥5 with attack score <5. |
| Bulky offense | Wall score ≥1.5 and attack score ≥2.2. |
| Fast offense | A visible roster that did not match a more specialized rule. |
| Unclear | No Pokémon were visible. |

`Fast offense` is therefore a fallback category. It should be interpreted more
cautiously than a label supported by a threshold, especially for partial teams.

## Independent strategy tags

Weather and tactical structures are not mutually exclusive with the pace
categories. A team can therefore be `Rush offense` with `Rain`, or `Balanced`
with `Hazard stack` and `Pivot / VoltTurn`.

Current tags include:

- Rain, sun, sand, and snow;
- screens or Aurora Veil;
- Sticky Web;
- hazards and hazard stacking;
- pivot / VoltTurn;
- hazard control;
- multiple setup threats;
- Trick Room;
- terrain;
- disruption;
- phazing;
- speed control;
- sacrifice support;
- delayed pressure; and
- anti-recovery pressure.

## Move evidence and coverage

Schema v3 stores move events as `Species :: Move`. Replay logs only reveal moves
that were actually used; they do not expose a player's complete imported set.
Consequently:

- schema-v1 and schema-v2 rows are classified from the roster only;
- schema-v3 rows use the roster plus observed moves;
- every result reports the classification basis; and
- the First-KO page reports the percentage of eligible team sides with move evidence.

Historical schema-v2 batches can be re-fetched with the resumable enrichment
command. The manifest upgrades a batch only after every replay in that batch
has been fetched, parsed, and validated.

## First-KO comparison

For every archetype the dashboard reports:

- eligible team sides;
- the number and share that took the first KO;
- win rate after taking the first KO;
- win rate without taking the first KO; and
- the within-archetype percentage-point difference.

These are descriptive associations. Team labels are estimated from incomplete
public replay evidence, and the comparison does not control for matchup,
rating differences, player repetition, concessions, or replay-selection bias.

## Validation roadmap

The next validation gate is a reviewed benchmark of current sample teams. Each
team should have a human-agreed primary archetype and tags. Changes to role
lists or thresholds should be accepted only when they improve benchmark
agreement without hiding the roster/move evidence behind the result.

---
layout: page
title: Project Journal Source
permalink: /reference/project-journal/
---

# Project Journal

This is the short story of the project: what problem it addresses, how the data
flows through the system, and how the dashboard became a player-coaching tool.

## 1. The problem

Individual Pokémon Showdown replays are useful, but they do not answer broader
questions about players, teams, or matchups. The project turns many public replay
logs into traceable evidence that can be explored in one place.

## 2. The pipeline

### 2.1 Find public replays

The scheduled job calls Pokémon Showdown’s replay-search endpoint for a format such
as Gen 9 OU. Results are collected newest-to-oldest using the `before` timestamp.
This lets the next run continue from the oldest known replay instead of starting
over. The sample is public and upload-driven, not a random sample of every battle.

### 2.2 Fetch and parse each battle

For every replay ID, the pipeline makes a second request for the replay’s JSON log.
The parser reads player names, ratings, winner, turns, revealed Pokémon, observed
moves, faint events, and first-KO fields. One battle becomes two team-level records:
one for each player.

### 2.3 Write durable Parquet batches

The records are written as compressed Parquet files. Batching keeps the data small,
column-oriented, and fast for Polars queries. The pipeline writes a temporary file
first and replaces the final file only after the write succeeds.

### 2.4 Maintain the manifest

The manifest is the pipeline’s index. It maps every `match_id` to its Parquet batch,
stores the total match count and oldest timestamp, records schema versions, and
tracks enrichment failures. This makes ingestion incremental and resumable: a crash
or failed API call does not require rebuilding completed work.

### 2.5 Enrich historical data

Older batches can be upgraded with first-KO and observed-move fields. Each replay is
validated before its rows replace its legacy rows. Failed IDs remain recorded so a
later run can retry them without losing the rest of the batch.

### 2.6 Publish a versioned release

GitHub Actions runs the scheduled ingestion and publishes Parquet archives and
manifest JSON as GitHub Release assets. GitHub is the durable data store; generated
data is not committed to the source branch.

### 2.7 Prepare the dashboard dataset

When Streamlit starts, it checks the release API, selects the archive and manifest
for the chosen format, validates asset IDs and available SHA-256 digests, checks the
manifest-to-Parquet match count, and builds a temporary consolidated Parquet file
for analysis. The dashboard reads the validated release, not a repository-local
data directory.

## 3. The analysis

The analysis layer turns team records into questions a player can inspect:

- Usage: how often a Pokémon appears in the filtered team records.
- Observed win rate: how often teams containing it won.
- Strategy: how visible rosters map to explainable archetypes.
- Matchups: which opponent strategies and Pokémon appear in a player’s losses.
- First KO: whether the side whose opponent faints first is more likely to win.

Every result keeps its denominator visible. The dashboard separates tied KOs, no-KO
finishes, partial rosters, and legacy records instead of silently treating them as
ordinary wins or losses. Because public replays are not random, these are descriptive
associations and do not prove that one choice causes a result.

## 4. The player coach

The most useful product question became: “What should this player review?” The coach
joins a player’s team record to the opponent’s record from the same match and asks:

1. Which opponent strategy has the highest loss rate against this player?
2. Which opponent Pokémon appear most often in the player’s losses?
3. Which of the player’s own strategies perform below their personal baseline?
4. Which of the player’s Pokémon and strategies appear to work well?

Recommendations use evidence thresholds and compare player results with overall
results. They point the player toward replays to review rather than claiming that a
Pokémon alone caused a loss.

## 5. The Cog/Op library

The installable `showdown-meta-lab` package exposes the project’s reusable functions.
Cogs do bounded work—parse a replay, check a dataset, classify a team, or calculate
evidence. Ops compose several Cogs into a pipeline review or metagame brief.

The package can be called from Python or the command line and returns structured,
JSON-friendly results. It works without an AI account. A future AI provider could
explain those results using Frames and evidence rules, but it would remain separate
from the deterministic source of truth.

## 6. The Python package

The installable `showdown-meta-lab` package makes the project reusable outside
the Streamlit dashboard. Its public functions include `run_replay_parser_cog`,
`run_dataset_quality_cog`, `run_team_strategy_cog`, `run_first_ko_evidence_cog`,
`run_pipeline_review_op`, and `run_metagame_brief_op`.

The package can be installed with:

```bash
python -m pip install -e .
```

Those functions return structured, JSON-friendly results and do not require an
AI account. The dashboard is one consumer of the package’s deterministic logic;
the command line and future AI explanation layer can consume the same results.

## 7. What changed

The project began as a broad analytics dashboard. It became more useful when the
interface centered on a concrete player question and reduced the number of charts
shown at once. The current design favors a few defensible comparisons over a wall
of unexplained metrics.

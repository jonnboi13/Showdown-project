# Cogs

A Cog is a bounded capability with a clear input and output. In this project,
the existing deterministic modules are the first Cogs:

- release validation and dataset preparation;
- replay parsing;
- schema coercion;
- usage and outcome analytics;
- first-KO analysis;
- explainable team-strategy classification;
- evidence selection.

The concrete library Cogs live in `showdown_cogs/`:

- `run_replay_parser_cog` parses a saved replay payload;
- `run_dataset_quality_cog` checks the consolidated dataset;
- `run_metagame_facts_cog` calculates headline facts;
- `run_first_ko_evidence_cog` returns analysis and source rows; and
- `run_team_strategy_cog` classifies one roster with observed-move evidence.

Future AI Cogs should consume these structured results rather than re-reading
raw Parquet files and independently recomputing facts. An explanation writer,
battle explainer, question router, or evidence reviewer can be added later
without changing the deterministic contracts.

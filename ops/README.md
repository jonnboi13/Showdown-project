# Ops

An Op composes Cogs into one requested outcome. The first proposed Ops are:

## Metagame briefing (`run_metagame_brief_op`)

1. Prepare a digest-validated tier dataset.
2. Run usage, outcome, and recent-change Cogs.
3. Attach sample sizes and uncertainty.
4. Select linked evidence.
5. Optionally ask an AI explanation Cog to summarize the result.
6. Review the explanation against the structured facts.

## Replay intake (`run_replay_intake_op`)

1. Accept one saved replay payload.
2. Parse it into the current two-row team schema.
3. Attach the Pokémon-analysis and pipeline-transparency Frames.
4. Return a versioned result that can be stored, reviewed, or explained.

## Pipeline review (`run_pipeline_review_op`)

1. Read a consolidated Parquet dataset.
2. Check schema, match pairing, duplicates, ratings, and version coverage.
3. Classify each check as pass, warning, or failure.
4. Return exact counts with the evidence and transparency Frames.

An Op is a workflow boundary, not necessarily a separate repository. These
Ops can remain Python modules or documented compositions inside this project.
The implementations in `showdown_ops/` do not call an AI provider.

---
layout: page
title: Cog/Op Python Library
permalink: /reference/cog-op-library/
---

# Cog/Op Python library

The distribution is named `showdown-meta-lab`. It exposes deterministic Cogs
and composed Ops through the `showdown_meta_lab` package. Installing and using
the library does not require an AI API key.

## Cogs

| Function | Responsibility |
|---|---|
| `run_replay_parser_cog` | Parse one saved replay payload into two team records. |
| `run_dataset_quality_cog` | Report schema, pairing, duplicate, and coverage health. |
| `run_metagame_facts_cog` | Calculate summary, first-KO, and usage-change facts. |
| `run_first_ko_evidence_cog` | Return the primary result, subgroups, and linked evidence rows. |
| `run_team_strategy_cog` | Classify one team into a pace archetype with structure tags and auditable evidence. |

## Ops

| Function | Cogs composed | Outcome |
|---|---|---|
| `run_replay_intake_op` | Replay parser | A versioned replay-intake result. |
| `run_pipeline_review_op` | Dataset quality | A complete deterministic health report. |
| `run_metagame_brief_op` | Quality, facts, and evidence | An AI-ready briefing package. |

## Python example

```python
from showdown_meta_lab import run_metagame_brief_op

brief = run_metagame_brief_op(
    "dataset.parquet",
    minimum_rating=1500,
)
print(brief["pipeline_review"]["status"])
print(brief["facts"]["summary"])
```

## Command-line example

```bash
showdown-meta-lab pipeline-review dataset.parquet
showdown-meta-lab metagame-brief dataset.parquet \
  --minimum-rating 1500 \
  --output briefing.json
```

The JSON file can be read by the Streamlit app, inspected directly, or supplied
to Codex with the Frames in `frames/`. Codex may explain the facts, but the
package remains usable when no model or API access is available.

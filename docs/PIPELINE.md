---
layout: page
title: Replay Data Pipeline
permalink: /reference/pipeline/
---

# Replay data pipeline

## Goal

The pipeline turns public Pokémon Showdown replay logs into a versioned,
validated dataset for the dashboard and Python library. Each battle should
produce two team records, one for each player. The pipeline preserves enough
metadata to trace a dashboard result back to a replay and its stored batch.

```mermaid
flowchart LR
    A[Discover replay IDs] --> B[Fetch JSON]
    B --> C[Parse two team records]
    C --> D[Validate and batch]
    D --> E[Publish release assets]
    E --> F[Admit and consolidate]
    F --> G[Run deterministic Cogs]
    G --> H[Compose Ops]
    H --> I[Dashboard or optional Codex explanation]
```

## Stages and contracts

| Stage | Input | Output | Validation and failure behavior |
|---|---|---|---|
| 1. Discover | Tier and optional timestamp cursor | Public replay IDs | Stop when a page contains known IDs; an empty page ends the run. |
| 2. Fetch | Replay ID | Showdown JSON payload | HTTP and malformed-payload failures are logged and skipped. |
| 3. Parse | Replay payload | Two team records | Extract players, teams, observed moves, winner, turns, ratings, and first-KO fields. |
| 4. Coerce | Parsed rows | Current physical schema | Missing legacy fields become null; types and column order are normalized. |
| 5. Batch | Valid parsed rows | Compressed Parquet file | Write to a pending file, then atomically replace the destination. |
| 6. Manifest | Match IDs and batch name | Match-to-file map and schema versions | Write atomically; counts are derived from mappings. |
| 7. Publish | Batches and manifests | GitHub Release assets | The release is the dashboard's source of truth. |
| 8. Admit | Release metadata and assets | Validated local cache | Check asset IDs, optional SHA-256 digests, safe extraction, and count gaps. |
| 9. Consolidate | Versioned Parquet batches | One temporary Parquet dataset | Coerce legacy and current rows to the same schema. |
| 10. Analyze | Consolidated dataset | Structured facts and evidence | Cogs calculate results; Ops compose them for the app or an explanation. |

## Important guarantees

- New batches and manifests use atomic replacement, so interrupted writes do
  not become valid data.
- Enrichment replaces a legacy batch only after every mapped replay has been
  fetched, parsed, and checked.
- A null first-KO field in a legacy row means “not parsed yet.” A schema-v2+ row
  with zero faints means “parsed, but no KO occurred.”
- A null `moves` field means the batch predates schema v3. An empty move list
  means the replay was parsed under v3 but exposed no move event.
- The dashboard validates the current release before querying it and keys the
  cache to release asset IDs.
- Concurrent app loads use separate hidden staging directories, and cache
  cleanup never removes another load's active staging work.
- If GitHub is temporarily unreachable or rate-limited, the app may use the
  newest completed cache that already passed release validation and labels it
  as a cached fallback.
- AI is never responsible for parsing, calculating metrics, or accepting data.

## Health report

`run_dataset_quality_cog` checks the consolidated dataset for:

- required columns;
- exactly two team rows per match;
- duplicate match-player rows;
- legacy schema coverage;
- missing ratings; and
- matches without exactly one winning team row.

The Cog returns `pass`, `warn`, or `fail` with counts and explanations. The
`pipeline-review` Op wraps this report with the evidence and transparency
Frames so it can be displayed directly or explained through Codex.

## Operational commands

```bash
python -m scripts.ingest --mode incremental
python -m scripts.ingest --mode enrich --max-enrichment-batches 10
python -m showdown_meta_lab pipeline-review path/to/dataset.parquet
python scripts/check_project.py
```

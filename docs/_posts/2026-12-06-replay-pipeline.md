---
layout: post
title: "How the Replay Data Pipeline Works"
date: 2026-11-08
order: 2
categories: [pipeline, engineering]
permalink: /blog/replay-pipeline/
previous_post:
  title: "Why Build a Pokémon Showdown Replay Analytics Lab?"
  url: /blog/why-this-project/
next_post:
  title: "The Manifest Is the Memory of the Pipeline"
  url: /blog/versioned-data/
---

## The dashboard begins before the dashboard

The visible app is only the last stage of the project. Before a chart can be
drawn, the pipeline has to find public replays, request their logs, interpret
the events, and publish a dataset that the app can trust.

The pipeline runs through GitHub Actions. On a scheduled run it discovers new
replay IDs for each supported format. For every replay, it requests the replay
JSON and parses that response into two team-level records—one for each player.

Each record can include:

- player name and rating;
- format and replay ID;
- revealed Pokémon;
- observed species/move pairs;
- winner and battle length;
- faint events and first-KO fields; and
- schema and enrichment status.

## Why two API calls matter

The search request answers “which replays exist?” The replay request answers
“what happened in this particular battle?” Keeping those jobs separate makes the
pipeline incremental. The search step can stop at known replay IDs, while the
detail step can retry failed or older records independently.

## From rows to Parquet

The parser produces structured Python records. The ingestion layer validates
them against the current schema, groups them into batches, and writes compressed
Parquet files. Parquet is a good fit because the dashboard frequently reads a
subset of columns across many rows, and Polars can query it efficiently.

The pipeline writes a pending file first. Only after the write and validation
succeed does it replace the final batch. That small detail matters: an
interrupted run should leave the previous valid batch available instead of
leaving behind a file that looks complete but is not.

## Publishing the result

The workflow packages each format's batches into a ZIP archive and publishes the
archives and manifests to the `v1.0.0` GitHub Release. The source branch contains
the code and contracts; the release contains the generated data.

When Streamlit starts, it reads the release metadata, downloads the required
assets, checks their identity and available digests, validates the match counts,
and consolidates the batches into a temporary local Parquet file. The app does
not depend on a repository-local `data/` directory.

That arrangement gives the project a clean boundary:

```text
public replays → API responses → parsed records → Parquet batches
→ manifest + release → validated cache → dashboard analysis
```

For the exact stage contracts, see the [technical pipeline reference]({{ site.baseurl }}/reference/pipeline/).


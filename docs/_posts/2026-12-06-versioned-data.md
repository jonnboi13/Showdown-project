---
layout: post
title: "The Manifest Is the Memory of the Pipeline"
date: 2026-11-07
order: 3
categories: [pipeline, data]
permalink: /blog/versioned-data/
previous_post:
  title: "How the Replay Data Pipeline Works"
  url: /blog/replay-pipeline/
next_post:
  title: "What Does the First KO Tell Us?"
  url: /blog/first-ko-study/
---

## A folder of Parquet files is not enough

The pipeline stores data in batches, but batches alone do not answer important
operational questions. Which replay is in which file? How many matches have been
collected? Which batches use the old schema? Which enrichment attempts failed?

The manifest answers those questions.

For each format, the manifest maps replay IDs to batch files and records counts,
timestamps, schema versions, and enrichment progress. It gives the pipeline an
index that is small enough to inspect and precise enough to resume from.

## Why this makes ingestion resumable

Suppose a run processes 500 replays and the network fails during the next batch.
The pipeline does not have to start over. Completed work is recorded in the
manifest, and the next run can skip known IDs or retry only the records that
remain incomplete.

The same idea applies to historical enrichment. Older rows can be upgraded with
first-KO and observed-move fields. A legacy batch is replaced only after every
replay mapped to that batch has been fetched, parsed, and validated. If one
replay fails, the old valid batch remains in place.

## Schema versions make missing information honest

Every team record has a schema version. Version 1 is legacy data. Version 2 adds
first-KO fields. Version 3 adds observed moves.

This distinction prevents two different situations from being confused:

- `null` first-KO data in a legacy row means the replay has not been enriched;
- a parsed replay with zero faint events means the battle ended without a KO.

Similarly, a null moves field means the batch predates move capture, while an
empty list means a current parser ran but the replay exposed no move event.

## The manifest as an audit trail

The manifest is useful beyond recovery. It lets the dashboard disclose coverage,
lets the pipeline review its own health, and lets a future reader trace a result
back to the files that produced it.

For a data-science project, that traceability is more valuable than simply
having a large number of rows. It makes the dataset easier to question, repair,
and explain.


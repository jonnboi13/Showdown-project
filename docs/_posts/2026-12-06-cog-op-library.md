---
layout: post
title: "Why the Project Includes a Python Library and Cog/Op Boundaries"
date: 2026-11-03
order: 7
categories: [engineering, package-design]
permalink: /blog/cog-op-library/
previous_post:
  title: "Turning Replay Statistics into a Player Coach"
  url: /blog/player-coach/
next_post:
  title: "Designing a Dashboard That Says What to Do Next"
  url: /blog/dashboard-design/
---

## The dashboard is not the whole project

The Streamlit app is the most visible consumer of the analysis, but the useful
logic should not live only inside page-rendering functions. The project therefore
packages its deterministic work as a Python library named `showdown-meta-lab`.

The public functions can parse a replay, inspect dataset health, calculate
metagame facts, classify a team, and produce First-KO evidence. They return
structured, JSON-friendly results that can be used from Python, the command
line, Streamlit, or a future explanation layer.

## Part of the project is learning a new architecture

I also chose this structure because I wanted to become familiar with the Cog
and Op format. This is my first project using that idea, so the boundaries are
deliberate practice as well as an implementation choice. Breaking the work into
small Cogs helps me learn how to define one responsibility, one input contract,
and one inspectable result. Composing those Cogs into Ops helps me practice
building a larger workflow without hiding every step inside one application
function.

The goal is not to suggest that every part of the project requires an AI model.
The replay parsing and statistical analysis remain deterministic. The Cog/Op
structure gives me a clear place to add an optional explanation layer later,
while keeping the underlying evidence useful and testable on its own.

## What a Cog means here

In this project, a Cog is a bounded deterministic capability. Examples include:

- parse one replay;
- classify one team;
- review dataset quality; and
- calculate First-KO evidence.

Each Cog has a narrow responsibility and produces facts that can be inspected.
It does not need a model to decide what the data means.

## What an Op means here

An Op composes Cogs into a larger outcome. A pipeline-review Op combines quality
checks into a report. A metagame-brief Op combines quality, facts, and evidence
into a package that could be shown directly or explained by an optional AI
provider.

This boundary keeps AI optional. Codex or another provider could turn structured
facts into prose, but it should not be responsible for parsing replay logs,
calculating win rates, or accepting a broken dataset.

## Why this matters for the project

The library makes the work reusable outside the web interface. It also gives the
project a testable seam: deterministic functions can be tested independently of
Streamlit presentation, and the dashboard can evolve without rewriting the
underlying analysis.

The package is installed with:

```bash
python -m pip install -e .
```


---
layout: post
title: "Designing a Dashboard That Says What to Do Next"
date: 2026-11-02
order: 8
categories: [product, interface]
permalink: /blog/dashboard-design/
previous_post:
  title: "Why the Project Includes a Python Library and Cog/Op Boundaries"
  url: /blog/cog-op-library/
next_post:
  title: "What the Data Cannot Tell Us Yet"
  url: /blog/limitations-next-steps/
---

## The problem with an information dump

Analytics dashboards often reward the builder for adding more metrics. The
viewer experiences the opposite: too many cards, charts, and labels make it
unclear which result matters.

The Meta Lab interface became clearer when I organized it around use cases:

- review a player;
- explore a Pokémon;
- inspect a battle; and
- study a research question such as the First-KO association.

The Player Coach is the primary entry point because it gives the app a practical
reason to use it. The overview and research pages remain available, but they do
not compete with the first question a player is likely to ask.

## Need to know, then nice to know

The first screen should answer the need-to-know questions quickly:

- What is this app for?
- Which player am I reviewing?
- Where does that player's win rate drop?
- What should I inspect next?

Details such as the full data dictionary, strategy thresholds, and release
validation belong in the technical reference pages. They are important,
but they should be available on demand rather than placed in front of every
visitor immediately.

## Visual consistency matters

The coach uses a consistent visual language: low win rates are red, high win
rates are green, and evidence counts remain beside the percentages. The First-KO
study uses a clear baseline and confidence interval so a chart communicates both
the result and its uncertainty.

That consistency lets a viewer read a new card without learning a new encoding.
It also makes the poster and the live app tell the same story.


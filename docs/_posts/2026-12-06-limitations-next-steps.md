---
layout: post
title: "What the Data Cannot Tell Us Yet"
date: 2026-11-01
order: 9
categories: [methodology, future-work]
permalink: /blog/limitations-next-steps/
previous_post:
  title: "Designing a Dashboard That Says What to Do Next"
  url: /blog/dashboard-design/
---

## Public replays are a selected sample

The dataset contains public replays, not every battle played on Pokémon
Showdown. Players choose which battles are saved and visible, and the sample can
change over time. Results should therefore be described as patterns in the
collected replay sample.

## Player skill and matchups are confounded

A Pokémon may appear in many losses because it is difficult to face, because it
was used by stronger opponents, or because it appeared in a particular period of
the metagame. A strategy may have a high win rate because of the players who
choose it. The current dashboard reports associations rather than causal
effects.

Repeated players also mean that battles are not fully independent observations.
The same account, team style, or matchup can appear many times in the sample.

## Partial rosters limit strategy conclusions

Replay logs reveal what appears during a battle, not necessarily the complete
imported team or moveset. The strategy classifier reports low confidence for
partial rosters and keeps move coverage visible.

## Next steps

The most valuable improvements are methodological as well as visual:

- add confidence intervals to more player-level comparisons;
- validate strategy labels against a reviewed sample-team benchmark;
- model rating difference and repeated-player effects;
- add time-based metagame comparisons;
- separate very short forfeit-heavy games from full battles; and
- add more replay-linked coaching explanations.

The goal is not to make the dashboard sound more certain. The goal is to make
the evidence more useful while being honest about what it can support.


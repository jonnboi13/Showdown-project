---
layout: post
title: "How the App Decides What Kind of Team It Is Looking At"
date: 2026-11-05
order: 5
categories: [analysis, strategy]
permalink: /blog/team-strategy-classification/
previous_post:
  title: "What Does the First KO Tell Us?"
  url: /blog/first-ko-study/
next_post:
  title: "Turning Replay Statistics into a Player Coach"
  url: /blog/player-coach/
---

## Strategy labels should be explainable

A team label can be useful, but it can also hide a lot of assumptions. I did not
want an opaque model to assign “offense” or “defense” without showing why. The
Meta Lab classifier uses deterministic rules based on visible Pokémon and
observed moves.

The broad categories are:

- **Rush offense:** many immediate pressure or setup signals, often with
  screens or webs and limited defensive room;
- **Fast offense:** several attackers and momentum tools;
- **Bulky offense:** offensive pressure supported by a defensive backbone;
- **Balanced:** multiple answers, progress-making tools, and ways to close;
- **Strong defense:** walls, recovery, status, and long-game resource control;
- **Unclear:** not enough revealed Pokémon to support a label.

## From roles to scores

The classifier counts conservative groups such as defensive anchors,
bulky-support Pokémon, recovery users, and offensive threats. It also records
independent tags such as rain, hazards, pivoting, screens, setup, and speed
control.

The primary archetype is assigned by ordered rules. This means a team that meets
the strong-defense rule does not later get relabeled as balanced just because it
also has some offensive Pokémon. The constants and thresholds live in the
versioned Python module and are covered by tests.

## Why partial teams receive low confidence

Replay logs do not always reveal the full six-Pokémon roster. A team may be
classified from the Pokémon and moves that appeared, but the label should not be
treated as a claim about the unrevealed members.

For that reason, partial rosters receive low confidence and the dashboard reports
move coverage separately. A schema-v3 replay with no observed move events is not
the same as a legacy replay that predates move capture.

## The classification is a research tool, not a verdict

The labels make subgroup comparisons possible. They do not replace competitive
team-building vocabulary or human review. The next validation step is a small
benchmark of sample teams with human-agreed labels and tags. Threshold changes
should improve agreement with that benchmark without hiding the evidence behind
the result.

The full score weights, thresholds, and independent tags are listed in the [team strategy reference]({{ site.baseurl }}/reference/team-strategy-classification/).


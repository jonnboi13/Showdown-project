---
layout: post
title: "What Does the First KO Tell Us?"
date: 2026-11-06
order: 4
categories: [analysis, first-ko]
permalink: /blog/first-ko-study/
previous_post:
  title: "The Manifest Is the Memory of the Pipeline"
  url: /blog/versioned-data/
next_post:
  title: "How the App Decides What Kind of Team It Is Looking At"
  url: /blog/team-strategy-classification/
---

## The research question

Among battles with an unambiguous first knockout, how often does the side that
gets that first KO go on to win?

This is a useful question because it describes an important turning point while
remaining easy to define from replay logs. It also creates a natural baseline:
an even split is 50%.

## Defining the event carefully

The analysis does not assume that the first fainting log line always identifies a
single attacker. Instead, it finds the first turn containing a faint event and
credits the side whose opponent alone fainted on that turn.

If both sides faint during the same turn, the result is marked as a tied first
KO and excluded from the primary denominator. A battle with no faint is kept as a
parsed no-KO result but is also excluded from the first-KO calculation.

This matters because forfeits, timeouts, self-KOs, hazards, recoil, and other
indirect effects can make a simple “who attacked first?” definition misleading.

## What the dashboard shows

The First-KO page reports the number of total battles, enriched battles,
eligible battles, tied KOs, parsed no-KO finishes, and legacy records. The main
win rate is shown with a Wilson 95% interval rather than as a bare percentage.

The page then breaks the result down by:

- turn of the first KO;
- ladder-rating band;
- team strategy;
- battle length; and
- linked source battles.

The purpose of those breakdowns is not to claim that a first KO causes a win.
They help identify where the association is strongest, where it weakens, and
which kinds of battles deserve closer review.

The formal definitions and exclusions are documented in the [First-KO analysis plan]({{ site.baseurl }}/reference/first-ko-analysis/).

## The statistical check

The 50% line is an even-split baseline. If the entire 95% interval sits above
50%, the observed result is distinguishable from an even split in this sample.
If the interval includes 50%, the sample does not separate the observed rate
from an even split with that level of confidence.

That language is intentionally narrower than “the first KO causes the win.”
Players, teams, matchups, concessions, and rating differences can influence
both the first KO and the final result.


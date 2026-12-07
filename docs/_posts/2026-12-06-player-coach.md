---
layout: post
title: "Turning Replay Statistics into a Player Coach"
date: 2026-11-04
order: 6
categories: [product, coaching]
permalink: /blog/player-coach/
previous_post:
  title: "How the App Decides What Kind of Team It Is Looking At"
  url: /blog/team-strategy-classification/
next_post:
  title: "Why the Project Includes a Python Library and Cog/Op Boundaries"
  url: /blog/cog-op-library/
---

## A dashboard needs a reason to return

The first version of the project was a broad analytics dashboard. It had useful
charts, but it often made the viewer do the final step: decide what the result
meant and what to review next.

The Player Coach was designed to make that next step explicit.

When a player is selected, the app joins that player's team record with the
opponent's record from the same match. It then compares strategies, opponent
Pokémon, the player's own Pokémon, and the player's overall baseline.

## What the coach highlights

The coach is organized around two questions.

### Where does the player's win rate drop?

- Which opponent strategy produces the lowest player win rate?
- Which opponent Pokémon are associated with the lowest player win rate?
- Which of the player's own strategies perform below the personal baseline?
- Which of the player's own Pokémon underperform compared with their overall
  result?

### What is working?

- Which strategy has the strongest observed win rate?
- Which Pokémon perform better for the player than in the overall sample?

Every visual uses win percentage as its scale. Red indicates a low win rate and
green indicates a high win rate. Fractions remain visible so a striking-looking
percentage cannot be separated from its evidence count.

## Why the coach does not claim causation

If a player wins only one of seven battles against a Pokémon, that is an
important review signal, but it is not proof that the Pokémon is an automatic
counter. The dashboard describes the observed matchup and links back to the
replays where it happened.

This is the difference between a coaching lead and a verdict. The app should
help a player choose which games to watch, not pretend that a single statistic
explains every decision in a battle.


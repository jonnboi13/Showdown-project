---
layout: default
title: Pokémon Showdown Meta Lab
---

# Pokémon Showdown Meta Lab

## From replay history to better battle decisions

Pokémon Showdown produces thousands of public battle replays, but an individual
replay only tells one small story. This project builds a reproducible pipeline
that turns those logs into evidence about teams, strategies, matchups, and
player decisions.

The project has two connected goals:

1. Build trustworthy, versioned data from a changing public source.
2. Turn that data into analysis a player can actually use.

## Project journal

- [Why build a replay analytics lab?]({{ site.baseurl }}/journal/why-this-project/)
- [How the replay pipeline works]({{ site.baseurl }}/journal/replay-pipeline/)
- [Why the manifest matters]({{ site.baseurl }}/journal/versioned-data/)
- [What the First-KO study asks]({{ site.baseurl }}/journal/first-ko-study/)
- [How team strategies are classified]({{ site.baseurl }}/journal/team-strategy-classification/)
- [Turning statistics into a player coach]({{ site.baseurl }}/journal/player-coach/)
- [The Python package and Cog/Op design]({{ site.baseurl }}/journal/cog-op-library/)
- [Building a useful dashboard]({{ site.baseurl }}/journal/dashboard-design/)
- [Limitations and next steps]({{ site.baseurl }}/journal/limitations-next-steps/)

## Explore the project

- [Live Streamlit dashboard](https://showdown-projectgit-mbetkr9fi9vhup2xqbggbq.streamlit.app)
- [Source repository](https://github.com/jonnboi13/Showdown-project)

### Technical reference

- [Architecture]({{ site.baseurl }}/reference/architecture/)
- [Pipeline contract]({{ site.baseurl }}/reference/pipeline/)
- [Data dictionary]({{ site.baseurl }}/reference/data-dictionary/)
- [First-KO analysis plan]({{ site.baseurl }}/reference/first-ko-analysis/)
- [Team strategy contract]({{ site.baseurl }}/reference/team-strategy-classification/)
- [Cog/Op library guide]({{ site.baseurl }}/reference/cog-op-library/)
- [Project journal source]({{ site.baseurl }}/reference/project-journal/)


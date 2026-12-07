---
layout: default
title: Pokémon Showdown Meta Lab Blog
---

# Pokémon Showdown Meta Lab Blog

## From replay history to better battle decisions

Pokémon Showdown produces thousands of public battle replays, but an individual
replay only tells one small story. This project builds a reproducible pipeline
that turns those logs into evidence about teams, strategies, matchups, and
player decisions.

The blog explains how the project was built, why its analysis is structured the
way it is, and what the results can—and cannot—say.

The project has two connected goals:

1. Build trustworthy, versioned data from a changing public source.
2. Turn that data into analysis a player can actually use.

## Blog posts

<div class="blog-grid">
{% for post in site.posts %}
  <article class="blog-card">
    <p class="blog-card-category">{{ post.categories | join: " · " }}</p>
    <h2><a href="{{ post.url | relative_url }}">{{ post.title }}</a></h2>
    <p class="blog-card-date">{{ post.date | date: "%B %-d, %Y" }}</p>
    <p>{{ post.excerpt | strip_html | truncate: 190 }}</p>
    <a class="blog-card-link" href="{{ post.url | relative_url }}">Read post →</a>
  </article>
{% endfor %}
</div>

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
- [Technical reference index]({{ site.baseurl }}/reference/)


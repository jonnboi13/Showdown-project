---
layout: default
title: Pokémon Showdown Meta Lab Blog
---

<div class="dex-home">
  <section class="dex-hero">
    <div class="dex-topline">
      <span>FIELD RESEARCH TERMINAL // SHWD-09</span>
      <span class="dex-online">● DATA ONLINE</span>
    </div>
    <div class="dex-hero-grid">
      <div class="dex-mark" aria-hidden="true">
        <div class="dex-ball"><span></span></div>
        <p>META LAB</p>
      </div>
      <div class="dex-hero-copy">
        <p class="dex-kicker">REPLAY EVIDENCE // PLAYER COACHING</p>
        <h1>Pokémon Showdown<br><em>Meta Lab</em></h1>
        <p class="dex-lede">Turn replay history into a next decision.</p>
        <p class="dex-body">A reproducible data pipeline and player-focused analysis lab for discovering what happens in competitive battles—and what to review next.</p>
        <div class="dex-chips">
          <span>REPLAY → EVIDENCE</span>
          <span>PIPELINE + ANALYSIS</span>
          <span>PLAYER COACH</span>
        </div>
      </div>
    </div>
    <div class="dex-hero-footer">
      <span>READ THE BUILD STORY</span>
      <a href="#blog-posts">↓ Open the field notes</a>
    </div>
  </section>

  <section class="dex-purpose">
    <div>
      <p class="section-kicker">MISSION BRIEF</p>
      <h2>From public replays to useful decisions.</h2>
    </div>
    <p>Each post follows one part of the journey: collect reliable evidence, explain the analysis, and turn patterns into a focused coaching question.</p>
  </section>

  <section id="blog-posts" class="dex-section">
    <div class="section-heading">
      <div>
        <p class="section-kicker">FIELD NOTES // {{ site.posts | size }} ENTRIES</p>
        <h2>Follow the build</h2>
      </div>
      <span class="section-index">01 / BLOG</span>
    </div>

    <div class="blog-grid">
{% assign ordered_posts = site.posts | sort: "order" %}
{% for post in ordered_posts %}
  <article class="blog-card">
    <div class="blog-card-topline"><span>{{ forloop.index | prepend: "0" | slice: -2, 2 }}</span><span>{{ post.categories | join: " · " }}</span></div>
    <h2><a href="{{ post.url | relative_url }}">{{ post.title }}</a></h2>
    <p class="blog-card-date">{{ post.date | date: "%B %-d, %Y" }}</p>
    <p>{{ post.excerpt | strip_html | truncate: 190 }}</p>
    <a class="blog-card-link" href="{{ post.url | relative_url }}">Read post →</a>
  </article>
{% endfor %}
</div>
  </section>

  <section class="dex-reference">
    <div>
      <p class="section-kicker">REFERENCE DECK // TECHNICAL READOUT</p>
      <h2>Need the system details?</h2>
      <p>Open the contracts, data definitions, and analysis notes behind the dashboard.</p>
    </div>
    <div class="reference-links">
      <a class="reference-primary" href="{{ site.baseurl }}/reference/">Open technical reference →</a>
      <a href="https://showdown-projectgit-mbetkr9fi9vhup2xqbggbq.streamlit.app">Launch live dashboard ↗</a>
      <a href="https://github.com/jonnboi13/Showdown-project">View source on GitHub ↗</a>
    </div>
  </section>
</div>


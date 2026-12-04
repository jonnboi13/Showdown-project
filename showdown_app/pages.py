"""Page-level composition for the linked Streamlit dashboard."""

from __future__ import annotations

from html import escape
from math import ceil
from urllib.parse import quote_plus

import polars as pl
import streamlit as st

from showdown_app.analytics import (
    compute_key_findings,
    get_match_details,
    match_profile_url,
    player_profile_url,
    pokemon_profile_url,
)
from showdown_app.charts import (
    first_ko_conversion_by_turn_chart,
    first_ko_rate_chart,
    pokemon_trend_chart,
    recovery_by_turn_chart,
    simple_bar_chart,
    strategy_recovery_chart,
    strategy_first_ko_chart,
    tied_strategy_chart,
    usage_bar_chart,
    usage_win_scatter,
)
from showdown_app.config import RELEASE_REPOSITORY, TIERS
from showdown_app.data_source import TierDataset
from showdown_app.services import (
    cached_first_ko_conversion_by_strategy_and_turn,
    cached_first_ko_by_rating,
    cached_first_ko_by_strategy,
    cached_tied_ko_by_strategy,
    cached_first_ko_by_turn,
    cached_first_ko_matches,
    cached_first_ko_summary,
    cached_recovery_by_strategy_and_turn,
    cached_tied_ko_matches,
    cached_player_leaderboard,
    cached_player_loss_analysis,
    cached_player_matchup_analysis,
    cached_player_profile,
    cached_pokemon_matches,
    cached_pokemon_names,
    cached_pokemon_teammates,
    cached_pokemon_trend,
    cached_rating_distribution,
    cached_recent_matches,
    cached_turn_distribution,
    cached_usage_movers,
)
from showdown_app.ui import (
    matches_table,
    pokemon_table,
    render_insight_card,
    render_plain_callout,
    render_section_intro,
    render_source_badge,
    render_team_card,
)


def _render_legacy_player_coach(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
    summary: dict,
    global_stats: pl.DataFrame,
) -> None:
    """Primary product surface: a compact, evidence-linked player snapshot."""
    st.markdown("## Player coaching")
    coach_leaderboard = cached_player_leaderboard(
        str(dataset.dataset_path),
        min_rating,
        minimum_matches=5,
    )
    player_options = ["Choose a player"] + coach_leaderboard["player"].to_list()
    selected_player = st.selectbox(
        "Select a public replay account",
        player_options,
    )
    if selected_player != "Choose a player":
        player_summary, player_pokemon, player_matches = cached_player_profile(
            str(dataset.dataset_path), selected_player, min_rating
        )
        loss_analysis = cached_player_loss_analysis(
            str(dataset.dataset_path), selected_player, min_rating
        )
        wins = player_matches.filter(pl.col("winner") == selected_player)
        losses = player_matches.filter(pl.col("loser") == selected_player)
        global_top = global_stats.head(30)
        global_names = global_top["pokemon"].to_list()
        global_rank = {name: index + 1 for index, name in enumerate(global_names)}
        global_reference = global_top.select([
            "pokemon",
            pl.col("win_rate").alias("global_win_rate"),
            pl.col("appearances").alias("global_appearances"),
        ])
        focused_pokemon = (
            player_pokemon
            .filter(pl.col("pokemon").is_in(global_names))
            .join(global_reference, on="pokemon", how="inner")
            .with_columns(
                (pl.col("win_rate") - pl.col("global_win_rate")).alias("gap")
            )
        )
        common_pokemon = focused_pokemon.sort("appearances", descending=True).head(1)
        minimum_watch_appearances = max(2, ceil(player_summary["matches"] * 0.10))
        watch_candidates = focused_pokemon.filter(
            (pl.col("appearances") >= minimum_watch_appearances)
            & (pl.col("gap") <= -0.08)
        )
        watch_pokemon = (
            watch_candidates.sort("gap").head(1)
            if not watch_candidates.is_empty()
            else pl.DataFrame()
        )
        average_win_turns = wins["turns"].mean() if not wins.is_empty() else None
        average_loss_turns = losses["turns"].mean() if not losses.is_empty() else None

        used_name = common_pokemon["pokemon"][0] if not common_pokemon.is_empty() else "—"
        watch_name = watch_pokemon["pokemon"][0] if not watch_pokemon.is_empty() else "No standout Pokémon"
        watch_rate = float(watch_pokemon["win_rate"][0]) if not watch_pokemon.is_empty() else 0
        watch_global_rate = float(watch_pokemon["global_win_rate"][0]) if not watch_pokemon.is_empty() else 0
        watch_appearances = int(watch_pokemon["appearances"][0]) if not watch_pokemon.is_empty() else 0
        watch_global_appearances = int(watch_pokemon["global_appearances"][0]) if not watch_pokemon.is_empty() else 0
        watch_rank = global_rank.get(watch_name, "—")
        win_width = max(4, min(100, round(float(player_summary["win_rate"]) * 100)))
        loss_width = max(4, 100 - win_width)
        max_turns = max(
            float(average_win_turns or 0), float(average_loss_turns or 0), 1
        )
        win_turn_width = max(4, round(float(average_win_turns or 0) / max_turns * 100))
        loss_turn_width = max(4, round(float(average_loss_turns or 0) / max_turns * 100))
        win_turn_text = f"{average_win_turns:.0f}" if average_win_turns is not None else "—"
        loss_turn_text = f"{average_loss_turns:.0f}" if average_loss_turns is not None else "—"
        first_ko_loss_rate = loss_analysis["first_ko_loss_rate"] or 0
        first_ko_width = max(4, min(100, round(first_ko_loss_rate * 100)))
        loss_pattern = loss_analysis["strategy_pattern"]
        overall_rate = float(player_summary["win_rate"])
        strategy_outlier = (
            loss_pattern is not None
            and loss_pattern["battles"] >= 5
            and float(loss_pattern["win_rate"]) <= overall_rate - 0.08
        )
        pattern_name = (
            loss_pattern["strategy"]
            if strategy_outlier
            else "No clear outlier"
        )
        pattern_rate = float(loss_pattern["win_rate"]) if strategy_outlier else overall_rate
        pattern_width = max(4, min(100, round(pattern_rate * 100)))
        if strategy_outlier:
            strategy_detail = (
                f"{loss_pattern['strategy']} · {loss_pattern['battles']} battles · meaningful gap"
            )
        elif loss_pattern:
            strategy_detail = (
                f"Lowest observed: {loss_pattern['strategy']} · no meaningful gap"
            )
        else:
            strategy_detail = "Not enough repeated strategy labels"
        typical_first_ko = loss_analysis["first_ko_loss_rate"] is None or 0.55 <= first_ko_loss_rate <= 0.65
        first_ko_display = "Typical" if typical_first_ko else f"{first_ko_loss_rate:.1%}"
        first_ko_detail = (
            f"{loss_analysis['first_ko_covered_losses']:,} covered losses · near sample baseline"
            if typical_first_ko
            else f"{loss_analysis['first_ko_covered_losses']:,} covered losses"
        )
        if not typical_first_ko and loss_analysis["first_ko_covered_losses"] >= 20 and first_ko_loss_rate >= 0.7:
            action_text = "Review the opening turns: most covered losses follow losing the first KO."
        elif average_loss_turns is not None and average_win_turns is not None and average_loss_turns < average_win_turns - 3:
            action_text = "Review early-game decisions: losses end notably sooner than wins."
        elif strategy_outlier:
            action_text = f"Compare {loss_pattern['strategy']} losses with your other team styles."
        elif not watch_pokemon.is_empty() and watch_rate < watch_global_rate - 0.08:
            action_text = (
                f"When using {watch_name}, this player won {watch_rate:.1%} of "
                f"{watch_appearances} battles vs {watch_global_rate:.1%} overall."
            )
        else:
            action_text = "Open individual losses to look for a repeatable turning point."
        if watch_pokemon.is_empty():
            watch_panel_html = (
                '<div class="snapshot-watch snapshot-watch-neutral">'
                '<div class="snapshot-label"><span>POKÉMON WATCHLIST</span>'
                '<span>NO STANDOUT</span></div>'
                f'<div class="watch-neutral-title">No top-30 Pokémon clears the evidence threshold.</div>'
                f'<div class="watch-meta">REQUIRES {minimum_watch_appearances}+'
                ' PLAYER TEAMS (10% OF SAMPLE) AND AN 8-POINT GAP VS OVERALL</div>'
                '</div>'
            )
        else:
            watch_panel_html = f"""
              <div class="snapshot-watch">
                <div class="snapshot-label"><span>WHEN THIS PLAYER USES {escape(watch_name).upper()}</span><span>OVERALL RANK #{watch_rank}</span></div>
                <div class="watch-meta">PLAYER'S TEAMS: {watch_appearances} BATTLES · ALL {escape(watch_name).upper()} TEAMS: {watch_global_appearances:,} BATTLES</div>
                <div class="bar-row"><span>PLAYER'S TEAMS</span><i class="loss" style="width:{max(4, round(watch_rate * 100))}%"></i><b>{watch_rate:.1%}</b></div>
                <div class="bar-row"><span>ALL TEAMS</span><i style="width:{max(4, round(watch_global_rate * 100))}%"></i><b>{watch_global_rate:.1%}</b></div>
                <small>This compares teams using {escape(watch_name)}, not opponents using it.</small>
              </div>
            """
        st.markdown(
            f"""
            <div class="player-snapshot">
              <div class="snapshot-heading">
                <div><span class="snapshot-kicker">PLAYER SNAPSHOT</span>
                <h2>{escape(selected_player)}</h2></div>
                <a href="{escape(player_profile_url(tier, min_rating, selected_player), quote=True)}"
                   target="_self">FULL PROFILE ↗</a>
              </div>
              <div class="snapshot-stats">
                <div><span>BATTLES</span><strong>{player_summary['matches']:,}</strong></div>
                <div><span>WINS</span><strong>{player_summary['wins']:,}</strong></div>
                <div><span>WIN RATE</span><strong>{player_summary['win_rate']:.1%}</strong></div>
              </div>
              <div class="snapshot-section">
                <div class="snapshot-label"><span>WIN / LOSS BALANCE</span><span>{player_summary['win_rate']:.1%} W</span></div>
                <div class="split-bar"><i style="width:{win_width}%"></i><b style="width:{loss_width}%"></b></div>
              </div>
              <div class="snapshot-columns">
                <div class="snapshot-panel">
                  <div class="snapshot-label">FIRST-KO CHECK</div>
                  <div class="snapshot-big">{first_ko_display}</div>
                  <small>LOSSES AFTER OPPONENT FIRST KO · {first_ko_detail.upper()}</small>
                  <div class="mini-bar"><i style="width:{first_ko_width}%"></i></div>
                </div>
                <div class="snapshot-panel">
                  <div class="snapshot-label">STRATEGY TO WATCH</div>
                  <div class="snapshot-big">{escape(pattern_name)}</div>
                  <small>{escape(strategy_detail.upper())}</small>
                  <div class="mini-bar"><i class="loss" style="width:{pattern_width}%"></i></div>
                </div>
              </div>
              <div class="snapshot-panel snapshot-timing">
                <div class="snapshot-label">WHEN LOSSES END</div>
                <div class="bar-row"><span>WINS</span><i style="width:{win_turn_width}%"></i><b>{win_turn_text}</b></div>
                <div class="bar-row"><span>LOSSES</span><i class="loss" style="width:{loss_turn_width}%"></i><b>{loss_turn_text}</b></div>
                <small>AVERAGE TURNS · {escape(used_name)} MOST USED</small>
              </div>
              <div class="snapshot-action"><span>ACTION TO REVIEW</span><strong>{escape(action_text)}</strong></div>
              {watch_panel_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="empty-coach-state">
              <div class="empty-coach-icon">?</div>
              <div><strong>Select a player</strong><span>See their record, team fingerprint, and battle pattern.</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_player_coach(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
    summary: dict,
    global_stats: pl.DataFrame,
) -> None:
    """Show the smallest useful coaching report: counters and review items."""
    st.markdown("## Player coaching")
    leaderboard = cached_player_leaderboard(
        str(dataset.dataset_path),
        min_rating,
        minimum_matches=3,
        limit=1000,
    )


    options = ["Choose a player"] + leaderboard["player"].to_list()
    player = st.selectbox(
        "Find a player · type to search",
        options,
        help="Start typing a public replay account name to filter the list.",
    )
    if player == "Choose a player":
        st.markdown(
            '<div class="empty-coach-state"><div class="empty-coach-icon">?</div>'
            '<div><strong>Select a player</strong><span>See what beats them and what to review on their own teams.</span></div></div>',
            unsafe_allow_html=True,
        )
        return

    player_summary, player_pokemon, _ = cached_player_profile(
        str(dataset.dataset_path), player, min_rating
    )
    loss_analysis = cached_player_loss_analysis(
        str(dataset.dataset_path), player, min_rating
    )
    matchup = cached_player_matchup_analysis(
        str(dataset.dataset_path), player, min_rating, global_stats
    )
    strategy_counters = matchup["strategy_counters"]
    pokemon_counters = matchup["pokemon_counters"]
    global_top = global_stats.head(30)
    global_names = global_top["pokemon"].to_list()
    global_reference = global_stats.select([
        "pokemon",
        pl.col("win_rate").alias("global_win_rate"),
        pl.col("appearances").alias("global_appearances"),
    ])
    own_review = (
        player_pokemon
        .join(global_reference, on="pokemon", how="inner")
        .with_columns(
            (pl.col("win_rate") - pl.col("global_win_rate")).alias("gap")
        )
        .filter(
            (pl.col("appearances") >= max(2, ceil(player_summary["matches"] * 0.10)))
            & (pl.col("global_appearances") >= 30)
            & (pl.col("gap") <= -0.08)
        )
        .sort("gap")
        .head(3)
    )
    own_success = (
        player_pokemon
        .join(global_reference, on="pokemon", how="inner")
        .with_columns(
            (pl.col("win_rate") - pl.col("global_win_rate")).alias("gap")
        )
        .filter(
            (pl.col("appearances") >= max(2, ceil(player_summary["matches"] * 0.10)))
            & (pl.col("global_appearances") >= 30)
        )
        .sort("gap", descending=True)
        .head(3)
    )
    if strategy_counters.is_empty():
        strategy_title = "No clear strategy counter"
        strategy_detail = "Not enough repeated matchups to separate strategies."
    else:
        strategy = strategy_counters.row(0, named=True)
        strategy_title = strategy["strategy"]
        strategy_detail = (
            f"{strategy['wins']:,} wins in {strategy['battles']:,} matchups "
            f"({strategy['win_rate']:.1%} player win rate)"
        )
    strategy_width = 0 if strategy_counters.is_empty() else round(float(strategy_counters["win_rate"][0]) * 100)
    own_strategy = loss_analysis["strategy_pattern"]
    strong_strategy = loss_analysis["strategy_strength"]
    own_strategy_is_outlier = (
        own_strategy is not None
        and own_strategy["battles"] >= 5
        and float(own_strategy["win_rate"]) <= float(player_summary["win_rate"]) - 0.08
    )
    if own_strategy_is_outlier:
        own_strategy_title = own_strategy["strategy"]
        own_strategy_detail = (
            f"{own_strategy['win_rate']:.1%} win rate across "
            f"{own_strategy['battles']} battles"
        )
        own_strategy_width = round(float(own_strategy["win_rate"]) * 100)
    else:
        own_strategy_title = "No clear outlier"
        own_strategy_detail = "Your repeated strategy results are broadly similar."
        own_strategy_width = round(float(player_summary["win_rate"]) * 100)
    if strong_strategy:
        strong_strategy_title = strong_strategy["strategy"]
        strong_strategy_detail = (
            f"{strong_strategy['win_rate']:.1%} win rate across "
            f"{strong_strategy['battles']} battles"
        )
        strong_strategy_width = round(float(strong_strategy["win_rate"]) * 100)
    else:
        strong_strategy_title = "No clear strength"
        strong_strategy_detail = "Not enough repeated strategy labels."
        strong_strategy_width = 0
    counter_rows = "".join(
        f'<div class="diagnostic-row"><span>{escape(row["pokemon"])}</span>'
        f'<i class="loss" style="width:{max(4, round(float(row["win_rate"]) * 100))}%"></i>'
        f'<b>{row["win_rate"]:.1%} · {row["wins"]}/{row["battles"]}</b></div>'
        for row in pokemon_counters.head(3).to_dicts()
    )
    if not counter_rows:
        counter_rows = '<div class="diagnostic-empty">No repeated top-30 counter yet.</div>'
    own_rows = "".join(
        f'<div class="diagnostic-row"><span>{escape(row["pokemon"])}</span>'
        f'<i class="loss" style="width:{max(4, round(float(row["win_rate"]) * 100))}%"></i>'
        f'<b>{row["win_rate"]:.1%} / {row["global_win_rate"]:.1%}</b></div>'
        for row in own_review.to_dicts()
    )
    if not own_rows:
        own_rows = '<div class="diagnostic-empty">No clear own-team outlier.</div>'
    success_rows = "".join(
        f'<div class="diagnostic-row"><span>{escape(row["pokemon"])}</span>'
        f'<i style="width:{max(4, round(float(row["win_rate"]) * 100))}%"></i>'
        f'<b>{row["win_rate"]:.1%} / {row["global_win_rate"]:.1%}</b></div>'
        for row in own_success.to_dicts()
    )
    if not success_rows:
        success_rows = '<div class="diagnostic-empty">No repeated Pokémon strength yet.</div>'

    st.markdown(
        f"""
        <div class="coach-report">
          <div class="coach-report-head">
            <div><span class="snapshot-kicker">LOSS DIAGNOSTIC</span><h2>{escape(player)}</h2></div>
            <a href="{escape(player_profile_url(tier, min_rating, player), quote=True)}" target="_self">FULL PROFILE ↗</a>
          </div>
          <div class="coach-report-stats"><span>{player_summary['matches']:,} BATTLES</span><span>{player_summary['win_rate']:.1%} WIN RATE</span></div>
          <div class="diagnostic-heading">WHERE WIN RATE DROPS</div>
          <div class="diagnostic-grid">
            <div class="diagnostic-card diagnostic-primary">
              <div class="snapshot-label">LOWEST WIN RATE AGAINST AN OPPONENT STRATEGY</div>
              <strong>{escape(strategy_title)}</strong>
              <small>{escape(strategy_detail)}</small>
              <div class="mini-bar"><i class="loss" style="width:{max(4, strategy_width)}%"></i></div>
            </div>
            <div class="diagnostic-card">
              <div class="snapshot-label">YOUR STRATEGY TO REVIEW</div>
              <strong>{escape(own_strategy_title)}</strong>
              <small>{escape(own_strategy_detail)}</small>
              <div class="mini-bar"><i class="loss" style="width:{max(4, own_strategy_width)}%"></i></div>
            </div>
            <div class="diagnostic-card">
              <div class="snapshot-label">LOWEST WIN RATE AGAINST OPPONENT POKÉMON</div>
              {counter_rows}
              <small>Bars show this player’s win rate when the opponent used that Pokémon. Fraction = wins / those matchups.</small>
            </div>
            <div class="diagnostic-card">
              <div class="snapshot-label">OWN POKÉMON TO REVIEW</div>
              {own_rows}
              <small>Bars show player win rate; the comparison is player / overall win rate.</small>
            </div>
          </div>
          <div class="diagnostic-heading diagnostic-heading-strength">WHAT IS WORKING</div>
          <div class="diagnostic-grid">
            <div class="diagnostic-card">
              <div class="snapshot-label">YOUR STRONGEST STRATEGY</div>
              <strong>{escape(strong_strategy_title)}</strong>
              <small>{escape(strong_strategy_detail)}</small>
              <div class="mini-bar"><i style="width:{max(4, strong_strategy_width)}%"></i></div>
            </div>
            <div class="diagnostic-card">
              <div class="snapshot-label">OWN POKÉMON THAT WORK WELL</div>
              {success_rows}
              <small>Player / overall win rate · enough player and global evidence.</small>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Explore")
    tools = [
        ("PLAYER", "Player explorer", f"?page=players&tier={tier}&rating={min_rating}"),
        ("REPLAY", "Battle explorer", f"?page=battles&tier={tier}&rating={min_rating}"),
        ("STUDY", "First-KO study", f"?page=first-ko&tier={tier}&rating={min_rating}"),
        ("META", "Metagame overview", f"?page=overview&tier={tier}&rating={min_rating}"),
    ]
    tool_columns = st.columns(4)
    for column, (label, title, url) in zip(tool_columns, tools, strict=True):
        with column:
            st.markdown(
                f'<a class="tool-tile" href="{escape(url, quote=True)}" target="_self">'
                f'<span>{escape(label)}</span><strong>{escape(title)} ↗</strong></a>',
                unsafe_allow_html=True,
            )


def render_project_journal(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
) -> None:
    """Render the short project story and design decisions."""
    st.markdown("## Project journal")
    render_section_intro(
        "A short record of what was built, why it was built that way, and what the "
        "data can—and cannot—say."
    )
    entries = [
        (
            "01 · The problem",
            "From replay logs to useful questions",
            "Pokémon Showdown provides individual public replays, but a replay does "
            "not answer broader questions about teams, players, or matchups. The "
            "project turns many logs into traceable evidence for a player-facing dashboard.",
        ),
        (
            "02 · The pipeline",
            "A daily path from API to dashboard",
            """### 1. Find public replays

The scheduled job calls Pokémon Showdown’s replay-search endpoint for a format such
as Gen 9 OU. Results are collected newest-to-oldest using the `before` timestamp,
so the next run can continue from the oldest known replay instead of starting over.

### 2. Fetch and parse each battle

For every replay ID, the pipeline makes a second request for the replay’s JSON log.
The parser reads the player names, ratings, winner, turns, revealed Pokémon,
observed moves, faint events, and first-KO fields. One battle becomes two team-level
records—one for each player.

### 3. Write durable batches

Those records are written as compressed Parquet files. Batching keeps the data small,
column-oriented, and fast for Polars queries. The pipeline writes a temporary file
first and replaces the final file only after the write succeeds.

### 4. Track everything in the manifest

The manifest is the pipeline’s index. It maps every `match_id` to its Parquet batch,
stores the total match count and oldest timestamp, records schema versions, and
tracks enrichment failures. This makes ingestion incremental and resumable: a crash
or failed API call does not require rebuilding completed work.

### 5. Enrich historical data

Older batches can be upgraded with first-KO and observed-move fields. Each replay is
validated before its rows replace the legacy rows. Failed IDs remain recorded so a
later run can retry them without losing the rest of the batch.

### 6. Publish a versioned release

GitHub Actions runs the scheduled ingestion and publishes the Parquet archives and
manifest JSON as GitHub Release assets. GitHub is the durable data store; generated
data is not committed to the source branch.

### 7. Prepare the dashboard dataset

When the Streamlit app starts, it checks the release API, selects the archive and
manifest for the chosen format, validates asset IDs and available SHA-256 digests,
checks the manifest-to-Parquet match count, and builds a temporary consolidated
Parquet file for analysis. The dashboard therefore reads the validated release,
not a random local data directory.""",
        ),
        (
            "03 · The analysis",
            "Descriptive evidence before strong conclusions",
            """The analysis layer turns team records into questions a player can inspect:

- **Usage:** how often a Pokémon appears in the filtered team records.
- **Observed win rate:** how often teams containing it won.
- **Strategy:** how visible rosters map to explainable archetypes.
- **Matchups:** which opponent strategies and Pokémon appear in a player’s losses.
- **First KO:** whether the side whose opponent faints first is more likely to win.

Every result keeps its denominator visible. The dashboard separates tied KOs, no-KO
finishes, partial rosters, and legacy records instead of silently treating them as
ordinary wins or losses. Because public replays are not random, these are descriptive
associations—not proof that one choice causes a result.""",
        ),
        (
            "04 · The player coach",
            "Turn statistics into something a player can use",
            """The coach joins a player’s team record to the opponent’s record from the same
match and asks four practical questions:

1. Which opponent strategy produces the lowest win rate for this player?
2. Which opponent Pokémon appear most often in the player’s losses?
3. Which of the player’s own strategies perform below their personal baseline?
4. Which of the player’s Pokémon and strategies appear to work well?

Recommendations use evidence thresholds and compare player results with overall
results. They point the player toward replays to review rather than claiming that a
Pokémon alone caused a loss.""",
        ),
        (
            "05 · The Cog/Op library",
            "Keep evidence separate from presentation",
            """The installable `showdown-meta-lab` package exposes the project’s reusable
functions. Cogs do bounded work—parse a replay, check a dataset, classify a team, or
calculate evidence. Ops compose several Cogs into a pipeline review or metagame brief.

The package can be called from Python or the command line and returns structured,
JSON-friendly results. It works without an AI account. A future AI provider could
explain those results using Frames and evidence rules, but it would remain separate
from the deterministic source of truth.""",
        ),
        (
            "06 · The Python package",
            "Make the work reusable outside the dashboard",
            "The installable showdown-meta-lab package exposes functions for replay "
            "parsing, dataset-quality checks, strategy classification, first-KO "
            "evidence, metagame facts, and composed Ops. The same functions can be "
            "called from Python or the command line without an AI account.",
        ),
        (
            "07 · What changed",
            "The important design lesson",
            "The project started as a broad analytics dashboard and became more useful "
            "when it centered on a concrete question: what should this player review? "
            "The current interface favors a few defensible comparisons over a wall of "
            "uninterpreted charts.",
        ),
    ]
    for label, heading, body in entries:
        with st.expander(f"{label}  ·  {heading}", expanded=label.startswith("01")):
            st.markdown(body)

    st.markdown("### Current project state")
    state_left, state_right = st.columns(2)
    with state_left:
        st.markdown(
            "**Working now**\n\n"
            "- GitHub Release-backed data pipeline\n"
            "- Installable Python library\n"
            "- Player loss diagnostic\n"
            "- First-KO research page"
        )
    with state_right:
        st.markdown(
            "**Next step**\n\n"
            "- Add richer turn-level coaching evidence\n"
            "- Show representative replay examples\n"
            "- Improve team-building recommendations"
        )

    with st.expander("Package quick reference"):
        st.code(
            """from showdown_meta_lab import (
    run_replay_parser_cog,
    run_team_strategy_cog,
    run_pipeline_review_op,
    run_metagame_brief_op,
)""",
            language="python",
        )
        st.caption(
            "Install with `python -m pip install -e .`; the package exposes "
            "reusable deterministic functions and JSON-friendly reports."
        )


def _rate_headline(
    frame: pl.DataFrame,
    rate_column: str,
    close_message: str,
    leader_message: str,
    spread_threshold: float = 0.06,
) -> str:
    """Turn a strategy comparison into a concise, data-led chart title."""
    rows = [
        row
        for row in frame.select(["strategy", rate_column]).to_dicts()
        if row[rate_column] is not None
    ]
    if not rows:
        return close_message
    rates = [float(row[rate_column]) for row in rows]
    if max(rates) - min(rates) <= spread_threshold:
        return close_message
    leader = max(rows, key=lambda row: float(row[rate_column]))
    return leader_message.format(strategy=leader["strategy"])


def _strategy_turn_changes(frame: pl.DataFrame) -> list[tuple[str, float]]:
    """Return each strategy's weighted late-minus-early win-rate change."""
    early_bands = {
        "Turns 1–5",
        "Turns 6–10",
        "Turns 11–15",
        "Turns 16–20",
    }
    late_bands = {"Turns 21–30", "Turns 31–40", "Turn 41+"}
    changes: list[tuple[str, float]] = []
    for strategy in frame["strategy"].unique(maintain_order=True).to_list():
        rows = frame.filter(pl.col("strategy") == strategy)
        early = rows.filter(pl.col("turn_band").is_in(early_bands))
        late = rows.filter(pl.col("turn_band").is_in(late_bands))
        early_teams = int(early["matches"].sum()) if not early.is_empty() else 0
        late_teams = int(late["matches"].sum()) if not late.is_empty() else 0
        if not early_teams or not late_teams:
            continue
        early_rate = float(early["wins"].sum()) / early_teams
        late_rate = float(late["wins"].sum()) / late_teams
        changes.append((strategy, late_rate - early_rate))
    return changes


def _recovery_turn_headline(frame: pl.DataFrame) -> str:
    """Describe which strategy gains the most recovery ground over time."""
    gains = _strategy_turn_changes(frame)
    if not gains:
        return "Longer battles give first-KO losers more room to recover"
    strategy, gain = max(gains, key=lambda item: item[1])
    if gain < 0.05:
        return "Battle length changes recovery only slightly across strategies"
    return f"{strategy} gains the most recovery ground after turn 20"


def _conversion_turn_headline(frame: pl.DataFrame) -> str:
    """Describe how first-KO conversion changes after turn 20."""
    changes = _strategy_turn_changes(frame)
    if not changes:
        return "Battle length adds context to the value of taking the first KO"
    strategy, change = max(changes, key=lambda item: abs(item[1]))
    if abs(change) < 0.05:
        return "First-KO conversion stays stable after turn 20"
    if change > 0:
        return f"{strategy} converts first KOs better after turn 20"
    return f"{strategy}'s first-KO advantage fades most after turn 20"


def _group_rate_headline(
    frame: pl.DataFrame,
    category: str,
    stable_message: str,
    peak_message: str,
) -> str:
    """Create a finding-led title for a grouped first-KO rate chart."""
    rows = [
        row
        for row in frame.select([category, "first_ko_win_rate"]).to_dicts()
        if row["first_ko_win_rate"] is not None
    ]
    if not rows:
        return stable_message
    rates = [float(row["first_ko_win_rate"]) for row in rows]
    if max(rates) - min(rates) <= 0.05:
        return stable_message
    leader = max(rows, key=lambda row: float(row["first_ko_win_rate"]))
    return peak_message.format(group=leader[category])


def render_overview(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
    summary: dict,
    stats: pl.DataFrame,
) -> None:
    findings = compute_key_findings(stats, summary["team_records"])
    most_used = findings["most_used"]
    strongest = findings["strongest_observed"]
    reliable = findings["strongest_lower_bound"]

    st.markdown("## What the data says")
    render_section_intro(
        "These are computed findings from the selected replay sample—not placeholder "
        "cards. Follow any card into the underlying Pokémon profile, teammates, and battles."
    )

    finding_1, finding_2, finding_3 = st.columns(3)
    with finding_1:
        render_insight_card(
            "Most common choice",
            most_used["pokemon"],
            (
                f"Appeared on {most_used['appearances']:,} teams, or "
                f"{most_used['usage_rate_pct']:.1f}% of this sample."
            ),
            pokemon_profile_url(tier, min_rating, most_used["pokemon"]),
        )
    with finding_2:
        render_insight_card(
            "Best observed result",
            strongest["pokemon"],
            (
                f"Won {strongest['win_rate']:.1%} of {strongest['appearances']:,} "
                f"appearances among Pokémon with at least {findings['sample_floor']:,} teams."
            ),
            pokemon_profile_url(tier, min_rating, strongest["pokemon"]),
        )
    with finding_3:
        render_insight_card(
            "Strongest uncertainty-adjusted result",
            reliable["pokemon"],
            (
                f"Its 95% interval starts at {reliable['win_rate_low']:.1%}; observed "
                f"win rate was {reliable['win_rate']:.1%} across "
                f"{reliable['appearances']:,} teams."
            ),
            pokemon_profile_url(tier, min_rating, reliable["pokemon"]),
        )

    ko_summary = cached_first_ko_summary(str(dataset.dataset_path), min_rating)
    st.markdown("## Active research question")
    research_card, research_status = st.columns([1.35, 1])
    with research_card:
        if ko_summary["unambiguous_matches"]:
            research_copy = (
                f"The side credited with the first KO won "
                f"{ko_summary['first_ko_win_rate']:.1%} of "
                f"{ko_summary['unambiguous_matches']:,} eligible battles."
            )
        else:
            research_copy = (
                "The analysis is defined and tested; historical replays are now "
                "being enriched with event-level KO data."
            )
        render_insight_card(
            "First KO study",
            "Does taking the first knockout predict winning?",
            research_copy,
            f"?page=first-ko&tier={tier}&rating={min_rating}",
            "Open the study →",
        )
    with research_status:
        total_matches = ko_summary["total_matches"]
        enriched = ko_summary["enriched_matches"]
        enrichment_share = enriched / total_matches if total_matches else 0
        st.markdown("### Research data readiness")
        st.progress(enrichment_share)
        st.caption(
            f"{enriched:,} of {total_matches:,} filtered battles have the "
            "event-level fields needed for this question."
        )
        st.markdown(
            "The study page reports exclusions and uncertainty instead of treating "
            "missing or ambiguous battles as losses."
        )

    st.markdown("## Team-building patterns")
    render_plain_callout(
        "Usage answers ‘how often was this Pokémon chosen?’ Win rate answers ‘how "
        "often did teams containing it win?’ A popular choice is not automatically a "
        "strong one, and a rare choice can look extreme because of a small sample."
    )
    usage_col, win_col = st.columns([1, 1.15])
    with usage_col:
        st.markdown("### The most common choices")
        usage_bar_chart(stats)
    with win_col:
        st.markdown("### Popularity versus outcomes")
        usage_win_scatter(stats, findings["sample_floor"])
        st.caption(
            f"Showing Pokémon that appeared on at least "
            f"{findings['sample_floor']:,} teams (1% of this sample)."
        )

    movers, _ = cached_usage_movers(str(dataset.dataset_path), min_rating)
    stable_movers = movers.filter(
        (pl.col("recent_appearances") >= 10)
        & (pl.col("previous_appearances") >= 10)
    )
    if not stable_movers.is_empty():
        st.markdown("## What changed in the latest week")
        render_section_intro(
            "This compares each Pokémon’s share of teams in the latest seven-day "
            "window with the seven days immediately before it."
        )
        gainers = stable_movers.head(8)
        decliners = stable_movers.sort("usage_change").head(8)
        change_left, change_right = st.columns(2)
        with change_left:
            st.markdown("### Largest gains")
            _render_mover_table(gainers)
        with change_right:
            st.markdown("### Largest declines")
            _render_mover_table(decliners)

    st.markdown("## What this battle sample contains")
    render_section_intro(
        "Rating is measured in Pokémon Showdown ladder points. For each battle, "
        "the dashboard averages the two recorded player ratings; for example, "
        "'Under 1,200' means the battle's average player rating was below 1,200."
    )
    distribution_left, distribution_right = st.columns(2)
    with distribution_left:
        st.markdown("### Battles by average ladder rating")
        simple_bar_chart(
            cached_rating_distribution(str(dataset.dataset_path), min_rating),
            "rating_band",
            "matches",
            "Battles",
            "#d9283b",
            sort_order=[
                "Under 1,200",
                "1,200–1,399",
                "1,400–1,599",
                "1,600–1,799",
                "1,800 and above",
            ],
            category_title="Average ladder rating",
        )
    with distribution_right:
        st.markdown("### Battles by number of turns")
        simple_bar_chart(
            cached_turn_distribution(str(dataset.dataset_path), min_rating),
            "turn_band",
            "matches",
            "Battles",
            "#249ccc",
            sort_order=["Under 10", "10–19", "20–29", "30–39", "40–59", "60+"],
            category_title="Battle length",
        )

    st.markdown("### Explore all Pokémon")
    pokemon_table(stats.head(30), tier, min_rating, "overview_pokemon_table")


def _render_mover_table(frame: pl.DataFrame) -> None:
    st.dataframe(
        frame.select([
            pl.col("pokemon").alias("Pokémon"),
            pl.col("previous_usage").alias("Previous"),
            pl.col("recent_usage").alias("Latest"),
            pl.col("usage_change").alias("Change"),
        ]),
        width="stretch",
        hide_index=True,
        column_config={
            "Previous": st.column_config.NumberColumn(format="%.1f%%"),
            "Latest": st.column_config.NumberColumn(format="%.1f%%"),
            "Change": st.column_config.NumberColumn(format="%+.1f pts"),
        },
    )


def render_pokemon_explorer(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
    stats: pl.DataFrame,
    requested_pokemon: str = "",
) -> None:
    if requested_pokemon:
        render_pokemon_profile(dataset, tier, min_rating, stats, requested_pokemon)
        return

    st.markdown("## Pokémon explorer")
    render_section_intro(
        "A Pokémon is one selectable team member. Compare how often each one appears, "
        "its observed outcomes, and the uncertainty around those outcomes."
    )
    render_plain_callout(
        "The 95% interval is deliberately shown beside win rate. Wide intervals mean "
        "the estimate is still uncertain, usually because there are few appearances."
    )

    filter_left, filter_middle, filter_right = st.columns([2, 1, 1])
    with filter_left:
        search = st.text_input("Search Pokémon", placeholder="Start typing a name")
    with filter_middle:
        minimum_appearances = st.number_input(
            "Minimum teams",
            min_value=1,
            max_value=max(1, int(stats.get_column("appearances").max())),
            value=10,
        )
    with filter_right:
        sort_choice = st.selectbox(
            "Sort by",
            ["Most used", "Highest win rate", "Strongest 95% low"],
        )

    filtered = stats.filter(pl.col("appearances") >= minimum_appearances)
    if search.strip():
        filtered = filtered.filter(
            pl.col("pokemon")
            .str.to_lowercase()
            .str.contains(search.strip().lower(), literal=True)
        )
    if sort_choice == "Highest win rate":
        filtered = filtered.sort("win_rate", descending=True)
    elif sort_choice == "Strongest 95% low":
        filtered = filtered.sort("win_rate_low", descending=True)

    pokemon_table(filtered, tier, min_rating, "pokemon_explorer_table")
    st.caption("Use the Open column to move from comparison to a connected profile.")
    st.markdown("## Outcome map")
    usage_win_scatter(filtered, minimum_appearances)


def render_pokemon_profile(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
    stats: pl.DataFrame,
    requested_pokemon: str,
) -> None:
    names = cached_pokemon_names(str(dataset.dataset_path))
    name_lookup = {name.lower(): name for name in names}
    selected = name_lookup.get(requested_pokemon.lower())
    if not selected:
        st.warning(f"No Pokémon named {requested_pokemon!r} was found in this tier.")
        st.markdown(
            f"[Return to the Pokémon explorer](?page=pokemon&tier={tier}&rating={min_rating})"
        )
        return

    row = stats.filter(pl.col("pokemon") == selected)
    st.markdown(f"[← All Pokémon](?page=pokemon&tier={tier}&rating={min_rating})")
    st.markdown(f"## {selected}")
    render_section_intro(
        "This profile connects aggregate results to daily trends, common teammates, "
        "and the individual battles behind the numbers."
    )

    if row.is_empty():
        st.info("This Pokémon has no appearances at the selected rating threshold.")
        return
    record = row.row(0, named=True)
    profile_1, profile_2, profile_3, profile_4 = st.columns(4)
    profile_1.metric("Teams", f"{record['appearances']:,}")
    profile_2.metric("Usage", f"{record['usage_rate_pct']:.1f}%")
    profile_3.metric("Observed win rate", f"{record['win_rate']:.1%}")
    profile_4.metric(
        "95% interval",
        f"{record['win_rate_low']:.1%}–{record['win_rate_high']:.1%}",
    )

    trend = cached_pokemon_trend(str(dataset.dataset_path), selected, min_rating)
    st.markdown("### Usage over time")
    pokemon_trend_chart(trend)

    teammate_col, context_col = st.columns([1.35, 1])
    teammates = cached_pokemon_teammates(
        str(dataset.dataset_path), selected, min_rating
    )
    with teammate_col:
        st.markdown("### Most common teammates")
        if teammates.is_empty():
            st.info("No teammate data is available.")
        else:
            _render_teammates(teammates, tier, min_rating)
    with context_col:
        st.markdown("### How to interpret this")
        render_plain_callout(
            "A teammate appearing often shows a common pairing, not proof that one "
            "caused the other to win. Strong players, team archetypes, and matchups "
            "can influence both selection and results."
        )

    st.markdown("### Battles containing this Pokémon")
    pokemon_matches = cached_pokemon_matches(
        str(dataset.dataset_path), selected, min_rating
    )
    matches_table(
        pokemon_matches,
        tier,
        min_rating,
        f"pokemon_matches_{tier}_{selected}",
    )


def _render_teammates(teammates: pl.DataFrame, tier: str, min_rating: int) -> None:
    display = teammates.with_columns(
        pl.col("pokemon")
        .map_elements(
            lambda name: pokemon_profile_url(tier, min_rating, name),
            return_dtype=pl.Utf8,
        )
        .alias("profile")
    ).select([
        pl.col("profile").alias("Profile"),
        pl.col("pokemon").alias("Pokémon"),
        pl.col("shared_teams").alias("Shared teams"),
        (pl.col("team_win_rate") * 100).round(1).alias("Team win rate"),
    ])
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        column_config={
            "Profile": st.column_config.LinkColumn("Open", display_text="View →"),
            "Team win rate": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )


def render_players(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
    requested_player: str = "",
) -> None:
    if requested_player:
        render_player_profile(dataset, tier, min_rating, requested_player)
        return

    st.markdown("## Player explorer")
    render_section_intro(
        "Compare activity and outcomes for public replay accounts, then follow a "
        "player into their Pokémon choices and battle history."
    )
    render_plain_callout(
        "A leaderboard based on public replays is not a complete ranking. It only "
        "describes matches present in this dataset and above your rating filter."
    )

    filter_1, filter_2 = st.columns([1, 2])
    with filter_1:
        minimum_matches = st.slider(
            "Minimum matches in sample", min_value=2, max_value=50, value=10
        )
    with filter_2:
        player_search = st.text_input(
            "Filter player names", placeholder="Search a public replay account"
        )

    leaderboard = cached_player_leaderboard(
        str(dataset.dataset_path), min_rating, minimum_matches
    )
    if player_search.strip():
        leaderboard = leaderboard.filter(
            pl.col("player")
            .str.to_lowercase()
            .str.contains(player_search.strip().lower(), literal=True)
        )

    if leaderboard.is_empty():
        st.info("No players match those filters.")
        return

    best_by_wins = leaderboard.row(0, named=True)
    best_rate = leaderboard.sort(
        ["win_rate", "matches"], descending=[True, True]
    ).row(0, named=True)
    leader_1, leader_2 = st.columns(2)
    with leader_1:
        render_insight_card(
            "Most wins in sample",
            best_by_wins["player"],
            (
                f"{best_by_wins['wins']:,} wins across "
                f"{best_by_wins['matches']:,} recorded battles."
            ),
            player_profile_url(tier, min_rating, best_by_wins["player"]),
        )
    with leader_2:
        render_insight_card(
            "Highest observed rate",
            best_rate["player"],
            f"{best_rate['win_rate']:.1%} across {best_rate['matches']:,} recorded battles.",
            player_profile_url(tier, min_rating, best_rate["player"]),
        )

    _render_player_table(leaderboard, tier, min_rating)


def _render_player_table(
    leaderboard: pl.DataFrame,
    tier: str,
    min_rating: int,
) -> None:
    display = leaderboard.with_columns(
        pl.col("player")
        .map_elements(
            lambda player: player_profile_url(tier, min_rating, player),
            return_dtype=pl.Utf8,
        )
        .alias("profile")
    ).select([
        pl.col("profile").alias("Profile"),
        pl.col("player").alias("Player"),
        pl.col("matches").alias("Battles"),
        pl.col("wins").alias("Wins"),
        (pl.col("win_rate") * 100).round(1).alias("Win rate"),
        pl.col("avg_rating").alias("Avg. rating"),
        pl.col("last_played_date").alias("Last seen"),
    ])
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        column_config={
            "Profile": st.column_config.LinkColumn("Open", display_text="View →"),
            "Win rate": st.column_config.NumberColumn(format="%.1f%%"),
            "Avg. rating": st.column_config.NumberColumn(format="%.0f"),
        },
    )


def render_player_profile(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
    player: str,
) -> None:
    summary, pokemon, matches = cached_player_profile(
        str(dataset.dataset_path), player, min_rating
    )
    st.markdown(f"[← Player explorer](?page=players&tier={tier}&rating={min_rating})")
    st.markdown(f"## Player: {player}")
    render_section_intro(
        "This profile connects one public replay account to its recorded results, "
        "most-used Pokémon, and individual battles."
    )
    if not summary["matches"]:
        st.warning("No matches were found for this player at the current threshold.")
        return

    metric_1, metric_2, metric_3, metric_4 = st.columns(4)
    metric_1.metric("Battles", f"{summary['matches']:,}")
    metric_2.metric("Wins", f"{summary['wins']:,}")
    metric_3.metric("Observed win rate", f"{summary['win_rate']:.1%}")
    metric_4.metric("Peak recorded rating", f"{summary['peak_rating']:,.0f}")

    st.markdown("### Most-used Pokémon")
    favorite_display = pokemon.head(20).with_columns(
        pl.col("pokemon")
        .map_elements(
            lambda name: pokemon_profile_url(tier, min_rating, name),
            return_dtype=pl.Utf8,
        )
        .alias("profile")
    ).select([
        pl.col("profile").alias("Profile"),
        pl.col("pokemon").alias("Pokémon"),
        pl.col("appearances").alias("Teams"),
        pl.col("wins").alias("Wins"),
        (pl.col("win_rate") * 100).round(1).alias("Win rate"),
    ])
    st.dataframe(
        favorite_display,
        width="stretch",
        hide_index=True,
        column_config={
            "Profile": st.column_config.LinkColumn("Open", display_text="View →"),
            "Win rate": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )

    st.markdown("### Recorded battles")
    matches_table(matches, tier, min_rating, f"player_matches_{quote_plus(player)}")


def render_battles(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
    requested_match: str = "",
) -> None:
    if requested_match:
        render_match_profile(dataset, tier, min_rating, requested_match)
        return

    st.markdown("## Battle explorer")
    render_section_intro(
        "Every aggregate result comes from individual public replays. Search the "
        "sample, open a battle, and follow either player or any team member."
    )
    filter_1, filter_2 = st.columns([2, 1])
    with filter_1:
        player_query = st.text_input(
            "Player name", placeholder="Leave blank for the latest battles"
        )
    with filter_2:
        limit = st.selectbox("Battles to show", [25, 50, 100], index=1)

    matches = cached_recent_matches(
        str(dataset.dataset_path), min_rating, player_query.strip(), limit
    )
    if matches.is_empty():
        st.info("No battles match that search.")
    else:
        matches_table(matches, tier, min_rating, "battle_explorer_table")


def render_first_ko_analysis(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
) -> None:
    """Render the research question even before enrichment is complete."""
    dataset_path = str(dataset.dataset_path)
    summary = cached_first_ko_summary(dataset_path, min_rating)
    total_matches = summary["total_matches"]
    enriched_matches = summary["enriched_matches"]
    eligible_matches = summary["unambiguous_matches"]
    enrichment_share = enriched_matches / total_matches if total_matches else 0
    analytic_share = eligible_matches / total_matches if total_matches else 0

    st.markdown("## Does getting the first KO predict the winner?")
    render_section_intro(
        "This study tests whether the player whose opponent loses the first Pokémon "
        "is more likely to win the battle. It is an association study, not proof that "
        "the first knockout caused the result."
    )
    render_plain_callout(
        "A knockout (KO) occurs when a Pokémon faints. The first-KO side is the one "
        "whose opponent alone has a Pokémon faint on the first turn containing any faint. "
        "The rating filter uses the average recorded player rating so neither side is dropped."
    )

    metric_1, metric_2, metric_3, metric_4 = st.columns(4)
    metric_1.metric("Filtered battles", f"{total_matches:,}")
    metric_2.metric("Event-level coverage", f"{enrichment_share:.1%}")
    metric_3.metric("Eligible battles", f"{eligible_matches:,}")
    metric_4.metric(
        "First-KO side win rate",
        (
            f"{summary['first_ko_win_rate']:.1%}"
            if summary["first_ko_win_rate"] is not None
            else "Waiting for data"
        ),
    )

    readiness_left, readiness_right = st.columns(2)
    with readiness_left:
        st.markdown("### Historical enrichment")
        st.progress(enrichment_share)
        st.caption(
            f"{enriched_matches:,} of {total_matches:,} battles have schema-v2+ "
            "event fields."
        )
    with readiness_right:
        st.markdown("### Analysis coverage")
        st.progress(analytic_share)
        st.caption(
            f"{eligible_matches:,} of {total_matches:,} battles currently have one "
            "unambiguous first-KO side."
        )

    if not eligible_matches:
        st.info(
            "No eligible first-KO battles are present in the current GitHub release "
            "for these filters yet. This is a data-readiness result—not evidence for "
            "or against the hypothesis. The page will populate as the release pipeline "
            "enriches historical replay batches."
        )
    else:
        rate = summary["first_ko_win_rate"]
        interval_low = summary["first_ko_win_rate_low"]
        interval_high = summary["first_ko_win_rate_high"]
        if interval_low > 0.5:
            direction = (
                "The interval is entirely above 50%, so this sample shows a positive "
                "association between taking the first KO and winning."
            )
        elif interval_high < 0.5:
            direction = (
                "The interval is entirely below 50%, so this sample does not show the "
                "expected positive association."
            )
        else:
            direction = (
                "The interval includes 50%, so this sample does not yet separate the "
                "observed rate from an even split with 95% confidence."
            )
        sample_note = (
            " The eligible sample is still small, so treat this as an early estimate."
            if eligible_matches < 30
            else ""
        )
        st.markdown("### Current result")
        st.success(
            f"The first-KO side won {summary['first_ko_wins']:,} of "
            f"{eligible_matches:,} eligible battles ({rate:.1%}). The Wilson 95% "
            f"interval is {interval_low:.1%}–{interval_high:.1%}. {direction}{sample_note}"
        )

        by_strategy = cached_first_ko_by_strategy(dataset_path, min_rating)
        if not by_strategy.is_empty():
            st.markdown("## First KO by team strategy")
            render_section_intro(
                "Teams are grouped by their overall pace and defensive structure. "
                "The plots compare how often each strategy earns the first KO with "
                "what happens after it wins or loses that opening exchange."
            )
            move_evidence_teams = by_strategy["move_evidence_teams"].sum()
            classified_team_sides = by_strategy["team_sides"].sum()
            move_evidence_share = (
                move_evidence_teams / classified_team_sides
                if classified_team_sides
                else 0
            )
            if move_evidence_share == 0:
                st.warning(
                    "The current release predates move capture, so these labels use "
                    "the six-Pokémon rosters only. New schema-v3 ingestion records "
                    "moves revealed in each replay; re-enrichment will make these "
                    "classifications more specific."
                )
            elif move_evidence_share < 1:
                st.info(
                    f"Observed move evidence is available for {move_evidence_share:.1%} "
                    "of eligible team sides. The remaining labels use roster-only signals."
                )

            strategy_chart_left, strategy_chart_right = st.columns(2)
            with strategy_chart_left:
                st.markdown(
                    "#### "
                    + _rate_headline(
                        by_strategy,
                        "first_ko_win_rate",
                        "Strategy barely changes the payoff from taking the first KO",
                        "{strategy} converts the first KO most often",
                    )
                )
                st.caption(
                    "Right means the strategy takes the first KO more often; higher "
                    "means it converts that advantage more often. Point size is sample size."
                )
                strategy_first_ko_chart(by_strategy)
            with strategy_chart_right:
                st.markdown(
                    "#### "
                    + _rate_headline(
                        by_strategy,
                        "without_first_ko_win_rate",
                        "No strategy clearly escapes the cost of losing the first KO",
                        "{strategy} recovers best after losing the first KO",
                    )
                )
                st.caption(
                    "Right means the strategy loses the first KO more often; higher "
                    "means it recovers from that disadvantage more successfully. "
                    "Point size is sample size."
                )
                strategy_recovery_chart(by_strategy)
            strategy_display = by_strategy.select([
                pl.col("strategy").alias("Strategy"),
                pl.col("technical_name").alias("Competitive term"),
                pl.col("team_sides").alias("Eligible team sides"),
                pl.col("first_ko_teams").alias("Took first KO"),
                (pl.col("first_ko_rate") * 100).alias("First-KO share"),
                (pl.col("first_ko_win_rate") * 100).alias("Win after first KO"),
                (
                    pl.col("without_first_ko_win_rate") * 100
                ).alias("Win without first KO"),
                (pl.col("first_ko_lift") * 100).alias("First-KO lift"),
                (pl.col("move_evidence_pct") * 100).alias("Move evidence"),
            ])
            with st.expander("Show strategy details"):
                st.dataframe(
                    strategy_display,
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "First-KO share": st.column_config.NumberColumn(format="%.1f%%"),
                        "Win after first KO": st.column_config.NumberColumn(format="%.1f%%"),
                        "Win without first KO": st.column_config.NumberColumn(format="%.1f%%"),
                        "First-KO lift": st.column_config.NumberColumn(format="%+.1f pp"),
                        "Move evidence": st.column_config.NumberColumn(format="%.1f%%"),
                    },
                )
            conversion_by_turn = cached_first_ko_conversion_by_strategy_and_turn(
                dataset_path,
                min_rating,
            )
            if not conversion_by_turn.is_empty():
                st.markdown(f"### {_conversion_turn_headline(conversion_by_turn)}")
                st.caption(
                    "This follows only team sides that took the first KO. Each point "
                    "shows how often they eventually won within that strategy and "
                    "battle-length band; point size shows the number of team sides."
                )
                first_ko_conversion_by_turn_chart(conversion_by_turn)
                with st.expander("Show first-KO conversion by battle length"):
                    st.dataframe(
                        conversion_by_turn.select([
                            pl.col("strategy").alias("Strategy"),
                            pl.col("turn_band").alias("Battle length"),
                            pl.col("matches").alias("First-KO teams"),
                            pl.col("wins").alias("Wins"),
                            (pl.col("win_rate") * 100).alias("Win rate"),
                        ]),
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Win rate": st.column_config.NumberColumn(format="%.1f%%"),
                        },
                    )

            recovery_by_turn = cached_recovery_by_strategy_and_turn(
                dataset_path,
                min_rating,
            )
            if not recovery_by_turn.is_empty():
                st.markdown(f"### {_recovery_turn_headline(recovery_by_turn)}")
                st.caption(
                    "Each point is the share of teams that still won after losing the "
                    "first KO. Point size shows the number of team sides in that band; "
                    "the added 21–30, 31–40, and 41+ bands preserve the later-battle detail."
                )
                recovery_by_turn_chart(recovery_by_turn)
                with st.expander("Show battle-length numbers"):
                    st.dataframe(
                        recovery_by_turn.select([
                            pl.col("strategy").alias("Strategy"),
                            pl.col("turn_band").alias("Battle length"),
                            pl.col("matches").alias("Lost-first-KO teams"),
                            pl.col("wins").alias("Wins"),
                            (pl.col("win_rate") * 100).alias("Win rate"),
                        ]),
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Win rate": st.column_config.NumberColumn(format="%.1f%%"),
                        },
                    )
            tied_by_strategy = cached_tied_ko_by_strategy(dataset_path, min_rating)
            if not tied_by_strategy.is_empty():
                st.markdown(
                    "### "
                    + _rate_headline(
                        tied_by_strategy,
                        "win_rate",
                        "Tied first KOs leave no clear strategy advantage",
                        "{strategy} leads tied-KO outcomes in this sample",
                    )
                )
                st.caption(
                    "These battles have no uniquely credited first-KO side. Both team "
                    "sides are retained, classified from the visible roster, and "
                    "compared by ordinary battle outcome and average battle length. "
                    "Point size shows sample size; partial rosters remain a visible limitation."
                )
                tied_strategy_chart(tied_by_strategy)
                tied_display = tied_by_strategy.select([
                    pl.col("strategy").alias("Strategy"),
                    pl.col("technical_name").alias("Competitive term"),
                    pl.col("team_sides").alias("Tied-battle team sides"),
                    pl.col("wins").alias("Wins"),
                    (pl.col("win_rate") * 100).alias("Win rate"),
                    pl.col("average_turns").alias("Average turns"),
                    pl.col("partial_team_sides").alias("Partial rosters"),
                    (pl.col("roster_complete_pct") * 100).alias("Complete rosters"),
                ])
                with st.expander("Show tied-KO numbers"):
                    st.dataframe(
                        tied_display,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Win rate": st.column_config.NumberColumn(format="%.1f%%"),
                            "Complete rosters": st.column_config.NumberColumn(format="%.1f%%"),
                        },
                    )
                tied_evidence = cached_tied_ko_matches(dataset_path, min_rating, 50)
                if not tied_evidence.is_empty():
                    st.markdown("### Fast tied battles and revealed teams")
                    st.caption(
                        "Sorted by battle length so early double-KO cases can be "
                        "inspected directly. These are visible rosters, not claims "
                        "that unrevealed Pokémon were absent."
                    )
                    st.dataframe(
                        tied_evidence.select([
                            pl.col("match_id").alias("Battle"),
                            pl.col("turns").alias("Turns"),
                            pl.col("winner").alias("Winner"),
                            pl.col("p1_result").alias("Side 1 result"),
                            pl.col("p1_strategy").alias("Side 1 strategy"),
                            pl.col("p1_roster_count").alias("Side 1 revealed"),
                            pl.col("p1_pokemon").alias("Side 1 Pokémon"),
                            pl.col("p2_result").alias("Side 2 result"),
                            pl.col("p2_strategy").alias("Side 2 strategy"),
                            pl.col("p2_roster_count").alias("Side 2 revealed"),
                            pl.col("p2_pokemon").alias("Side 2 Pokémon"),
                        ]),
                        width="stretch",
                        hide_index=True,
                    )
            with st.expander("How the strategy labels work"):
                st.markdown(
                    "The classifier adds wall and attack evidence, then evaluates "
                    "these rules from top to bottom. The first matching rule wins."
                )
                st.dataframe(
                    pl.DataFrame([
                        {
                            "Archetype": "Strong defense",
                            "Rule": (
                                "3+ defensive anchors; 3+ recovery users; or wall "
                                "score ≥7 with attack score <4"
                            ),
                        },
                        {
                            "Archetype": "Rush offense",
                            "Rule": (
                                "Screens/webs with wall score <3; or attack score "
                                "≥6 with wall score <2.8"
                            ),
                        },
                        {
                            "Archetype": "Balanced",
                            "Rule": (
                                "2+ anchors; 1 anchor + 2 bulky supports and at most "
                                "2 threats; or wall score ≥5 with attack score <5"
                            ),
                        },
                        {
                            "Archetype": "Bulky offense",
                            "Rule": "Wall score ≥1.5 and attack score ≥2.2",
                        },
                        {
                            "Archetype": "Fast offense",
                            "Rule": "Visible roster that did not match a rule above",
                        },
                        {
                            "Archetype": "Unclear",
                            "Rule": "No Pokémon were visible",
                        },
                    ]),
                    width="stretch",
                    hide_index=True,
                )
                st.caption(
                    "Wall score: defensive anchors +2.0, bulky support +0.8, "
                    "recovery users +0.9, defensive utility users +0.35. Attack "
                    "score: offensive threats +1.2 and setup users +1.1."
                )
                for row in by_strategy.iter_rows(named=True):
                    st.markdown(
                        f"**{row['strategy']} ({row['technical_name']}):** "
                        f"{row['strategy_description']}"
                    )
                st.caption(
                    "Weather, screens, hazards, pivoting, disruption, speed control, "
                    "terrain, and Trick Room are separate tags because they can occur "
                    "inside multiple pace archetypes."
                )
                st.markdown(
                    "[Read the full classification contract on GitHub]"
                    "(https://github.com/jonnboi13/showdown-cog-op/blob/main/"
                    "docs/TEAM_STRATEGY_CLASSIFICATION.md)"
                )

        by_turn = cached_first_ko_by_turn(dataset_path, min_rating)
        by_rating = cached_first_ko_by_rating(dataset_path, min_rating)
        if not by_turn.is_empty() or not by_rating.is_empty():
            st.markdown("## Where the relationship changes")
            render_section_intro(
                "Breaking the result down helps test whether an early advantage behaves "
                "differently in short versus long battles or across skill levels. Small "
                "groups can move sharply, so each point includes its match count on hover."
            )
            chart_left, chart_right = st.columns(2)
            with chart_left:
                if by_turn.is_empty():
                    st.markdown("### First-KO timing is not available yet")
                    st.info("No timing groups are available yet.")
                else:
                    st.markdown(
                        "### "
                        + _group_rate_headline(
                            by_turn,
                            "turn_band",
                            "First-KO conversion stays stable across timing bands",
                            "First-KO conversion peaks in {group}",
                        )
                    )
                    first_ko_rate_chart(by_turn, "turn_band", "First-KO turn")
            with chart_right:
                if by_rating.is_empty():
                    st.markdown("### Ladder-rating groups are not available yet")
                    st.info("No rating groups are available yet.")
                else:
                    st.markdown(
                        "### "
                        + _group_rate_headline(
                            by_rating,
                            "rating_band",
                            "First-KO conversion stays stable across ladder ratings",
                            "First-KO conversion peaks at {group}",
                        )
                    )
                    first_ko_rate_chart(
                        by_rating,
                        "rating_band",
                        "Average Pokémon Showdown ladder rating",
                    )

    st.markdown("## What enters the calculation")
    inclusion_left, exclusion_right = st.columns(2)
    with inclusion_left:
        st.markdown("### Included")
        st.markdown(
            "- One battle contributes one outcome.\n"
            "- Exactly one side is credited on the first turn containing a faint.\n"
            "- The credited side’s final win/loss result becomes the study outcome."
        )
    with exclusion_right:
        st.markdown("### Excluded from the main rate")
        st.markdown(
            f"- **{summary['tied_matches']:,}** same-turn double-KO battles.\n"
            f"- **{summary['no_ko_matches']:,}** completed battles with no parsed KO.\n"
            f"- **{total_matches - enriched_matches:,}** legacy battles awaiting enrichment."
        )

    if eligible_matches:
        evidence = cached_first_ko_matches(dataset_path, min_rating, 50)
        if not evidence.is_empty():
            st.markdown("## Battles behind the result")
            render_section_intro(
                "These are the latest eligible source battles. Open a battle to inspect "
                "both teams, or open the credited player’s profile to explore their sample."
            )
            _render_first_ko_evidence(evidence, tier, min_rating)

    st.markdown("## Interpretation guardrails")
    render_plain_callout(
        "A higher win rate would show that first KO is a useful signal in this replay "
        "sample. It would not prove causation: player skill, matchup, team strength, "
        "sacrifices, recoil, and replay-selection behavior can affect both first KO "
        "and victory."
    )
    with st.expander("Research roadmap"):
        st.markdown(
            "1. Complete schema-v3 enrichment and report move coverage by format.\n"
            "2. Compare the overall rate with timing and rating subgroups.\n"
            "3. Validate strategy labels against reviewed sample teams and add controls "
            "for rating difference, battle length, and team composition.\n"
            "4. Test robustness across formats and future game generations."
        )


def _render_first_ko_evidence(
    evidence: pl.DataFrame,
    tier: str,
    min_rating: int,
) -> None:
    display = evidence.with_columns([
        pl.col("match_id")
        .map_elements(
            lambda match_id: match_profile_url(tier, min_rating, match_id),
            return_dtype=pl.Utf8,
        )
        .alias("battle_link"),
        pl.col("first_ko_player")
        .map_elements(
            lambda player: player_profile_url(tier, min_rating, player),
            return_dtype=pl.Utf8,
        )
        .alias("player_link"),
        pl.when(pl.col("first_ko_won"))
        .then(pl.lit("Won"))
        .otherwise(pl.lit("Lost"))
        .alias("outcome"),
    ]).select([
        pl.col("battle_link").alias("Battle"),
        pl.col("played_at").alias("Played"),
        pl.col("player_link").alias("Player profile"),
        pl.col("first_ko_player").alias("First-KO player"),
        pl.col("outcome").alias("Result"),
        pl.col("first_ko_strategy").alias("Strategy"),
        pl.col("strategy_tags").alias("Strategy tags"),
        pl.col("strategy_basis").alias("Label basis"),
        pl.col("first_ko_turn").alias("KO turn"),
        pl.col("first_ko_victim").alias("First faint"),
        pl.col("avg_rating").alias("Avg. rating"),
        pl.col("turns").alias("Battle turns"),
    ])
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        column_config={
            "Battle": st.column_config.LinkColumn("Battle", display_text="Open →"),
            "Player profile": st.column_config.LinkColumn(
                "Profile", display_text="View →"
            ),
            "Avg. rating": st.column_config.NumberColumn(format="%.0f"),
        },
    )


def render_match_profile(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
    match_id: str,
) -> None:
    records = get_match_details(dataset.dataset_path, match_id)
    st.markdown(f"[← Battle explorer](?page=battles&tier={tier}&rating={min_rating})")
    st.markdown(f"## Battle: `{match_id}`")
    if len(records) != 2:
        st.warning("This battle was not found in the current GitHub-backed dataset.")
        return

    winner = next((record for record in records if record.get("won")), records[0])
    loser = next((record for record in records if not record.get("won")), records[1])
    ratings = [record["rating"] for record in records if record.get("rating")]
    average_rating = sum(ratings) / len(ratings) if ratings else 0
    replay_url = f"https://replay.pokemonshowdown.com/{match_id}"

    schema_version = max(record.get("schema_version") or 1 for record in records)
    if schema_version < 2:
        first_ko_status = "Awaiting enrichment"
    elif any(record.get("first_ko_tied") for record in records):
        first_ko_status = "Same-turn tie"
    elif max(record.get("total_faints") or 0 for record in records) == 0:
        first_ko_status = "No KO recorded"
    else:
        first_ko_turn = next(
            (
                record.get("first_ko_turn")
                for record in records
                if record.get("first_ko_turn")
            ),
            None,
        )
        first_ko_status = f"Turn {first_ko_turn}" if first_ko_turn else "Unavailable"

    metric_1, metric_2, metric_3, metric_4 = st.columns(4)
    metric_1.metric("Turns", winner.get("turns", "—"))
    metric_2.metric(
        "Average rating", f"{average_rating:,.0f}" if average_rating else "—"
    )
    metric_3.metric("Format", TIERS[tier].label)
    metric_4.metric("First KO", first_ko_status)
    st.link_button("Watch the original replay ↗", replay_url, type="primary")

    credited = next(
        (record for record in records if record.get("got_first_ko") is True),
        None,
    )
    if credited:
        outcome = "won" if credited.get("won") else "lost"
        victim = credited.get("first_ko_victim") or "an opposing Pokémon"
        credited_player_url = player_profile_url(
            tier, min_rating, credited["player"]
        )
        victim_url = pokemon_profile_url(tier, min_rating, victim)
        st.markdown(
            f"**First-KO evidence:** [{credited['player']}]({credited_player_url}) "
            f"was credited on turn {credited.get('first_ko_turn')} when "
            f"[{victim}]({victim_url}) fainted first; that player **{outcome}** the battle."
        )
    elif schema_version < 2:
        st.caption(
            "This legacy battle has not been enriched with event-level first-KO data yet."
        )

    team_1, team_2 = st.columns(2)
    with team_1:
        render_team_card(winner, "Winner", tier, min_rating)
    with team_2:
        render_team_card(loser, "Runner-up", tier, min_rating)

    render_plain_callout(
        "Click either player name to see their record in this sample, or click a "
        "Pokémon to see its aggregate performance, common teammates, and other battles."
    )


def render_methodology(
    dataset: TierDataset,
    tier: str,
    min_rating: int,
    summary: dict,
) -> None:
    st.markdown("## About the data")
    render_section_intro(
        "This page makes the pipeline, definitions, and limitations visible so the "
        "analysis can be evaluated instead of treated as a black box."
    )
    render_source_badge(dataset)

    source_1, source_2, source_3 = st.columns(3)
    source_1.metric("Manifest battles", f"{dataset.remote_match_count:,}")
    source_2.metric("Archive battles", f"{dataset.actual_match_count:,}")
    source_3.metric("Archive team records", f"{dataset.record_count:,}")
    if dataset.integrity_gap:
        st.warning(
            "The current release manifest and Parquet archive differ by "
            f"{abs(dataset.integrity_gap):,} battle. The dashboard reports results "
            "from the Parquet records actually present and discloses the gap here."
        )

    st.markdown("### Data flow")
    st.code(
        "Pokémon Showdown public replay API\n"
        "        ↓\n"
        "Scheduled GitHub Actions ingestion\n"
        "        ↓\n"
        "Versioned GitHub Release assets + manifests\n"
        "        ↓\n"
        "Digest-validated temporary cache\n"
        "        ↓\n"
        "Polars queries → linked Streamlit analysis",
        language="text",
    )
    st.caption(
        "The app checks the GitHub release metadata before using a cache. Repository-local "
        "data is not used by the dashboard."
    )

    st.markdown("### First-KO study definition")
    st.markdown(
        "The first-KO side is the player whose opponent alone has a Pokémon faint on "
        "the first turn containing a faint. Same-turn double KOs and no-KO finishes "
        "are disclosed separately and excluded from the primary win-rate denominator. "
        "This turn-level rule cannot always identify indirect or self-inflicted damage, "
        "so the result is described as an association rather than a causal effect."
    )

    definition_left, definition_right = st.columns(2)
    with definition_left:
        st.markdown("### Core definitions")
        st.markdown(
            """
            - **Battle / match:** one completed replay between two players.
            - **Team record:** one player’s side of a battle. Each battle normally creates two.
            - **Usage rate:** the share of filtered team records containing a Pokémon.
            - **Observed win rate:** wins divided by appearances in this replay sample.
            - **Ladder rating:** player Elo from the replay log when available; legacy
              rows use the replay-level rating.
            - **95% interval:** a Wilson score interval showing uncertainty around win rate.
            """
        )
    with definition_right:
        st.markdown("### Important limitations")
        st.markdown(
            """
            - Public replays are not a random sample of every battle played.
            - Win rate is descriptive, not causal.
            - Team composition, player skill, and matchups are confounded.
            - Player names are public account identifiers and may not represent unique people.
            - Daily ingestion and API availability affect coverage.
            """
        )

    st.markdown("### Repository organization")
    st.code(
        "showdown_app/   application logic, data access, analytics, UI\n"
        "showdown_pipeline/ versioned parsing, ingestion, enrichment\n"
        "scripts/        command-line entry points and project checks\n"
        "tests/          deterministic unit and smoke tests\n"
        "docs/           architecture and data dictionary\n"
        ".github/        scheduled data pipeline\n"
        "app.py          Streamlit entry point",
        language="text",
    )

    st.markdown("### Source links")
    st.markdown(
        f"- [GitHub repository](https://github.com/{RELEASE_REPOSITORY})\n"
        f"- [Current data release]({dataset.release_url})\n"
        "- [Pokémon Showdown replays](https://replay.pokemonshowdown.com/)"
    )

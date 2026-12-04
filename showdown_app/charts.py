"""Vega-Lite chart specifications used across dashboard pages."""

from __future__ import annotations

import polars as pl
import streamlit as st


def first_ko_rate_chart(
    frame: pl.DataFrame,
    category: str,
    category_title: str,
) -> None:
    """Plot first-KO win rates as points with an even-chance reference line."""
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"values": frame.to_dicts()},
        "height": 330,
        "layer": [
            {
                "mark": {
                    "type": "line",
                    "point": {"filled": True, "size": 150},
                    "strokeWidth": 2.5,
                    "color": "#d9283b",
                },
                "encoding": {
                    "x": {
                        "field": category,
                        "type": "nominal",
                        "title": category_title,
                        "sort": None,
                    },
                    "y": {
                        "field": "first_ko_win_rate",
                        "type": "quantitative",
                        "title": "First-KO side win rate",
                        "axis": {"format": ".0%"},
                        "scale": {"zero": False, "nice": True},
                    },
                    "tooltip": [
                        {"field": category, "type": "nominal", "title": category_title},
                        {
                            "field": "first_ko_win_rate",
                            "type": "quantitative",
                            "title": "Win rate",
                            "format": ".1%",
                        },
                        {"field": "matches", "type": "quantitative", "title": "Matches"},
                    ],
                },
            },
            {
                "mark": {
                    "type": "rule",
                    "strokeDash": [6, 5],
                    "strokeWidth": 2,
                    "color": "#249ccc",
                },
                "encoding": {"y": {"datum": 0.5}},
            },
        ],
        "config": {"view": {"stroke": None}},
    }
    st.vega_lite_chart(spec=spec, width="stretch", theme=None)


def strategy_first_ko_chart(frame: pl.DataFrame) -> None:
    """Relate first-KO acquisition to conversion for each team strategy."""
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"values": frame.to_dicts()},
        "height": 360,
        "layer": [
            {
                "mark": {
                    "type": "rule",
                    "strokeDash": [6, 5],
                    "strokeWidth": 2,
                    "color": "#249ccc",
                },
                "encoding": {"y": {"datum": 0.5}},
            },
            {
                "mark": {"type": "point", "filled": True, "opacity": 0.9},
                "encoding": {
                    "x": {
                        "field": "first_ko_rate",
                        "type": "quantitative",
                        "title": "How often the strategy takes the first KO",
                        "axis": {"format": ".0%"},
                        "scale": {"zero": False, "nice": True},
                    },
                    "y": {
                        "field": "first_ko_win_rate",
                        "type": "quantitative",
                        "title": "Win rate after taking the first KO",
                        "axis": {"format": ".0%"},
                        "scale": {"zero": False, "nice": True},
                    },
                    "size": {
                        "field": "first_ko_teams",
                        "type": "quantitative",
                        "title": "First-KO team sides",
                        "scale": {"range": [100, 650]},
                    },
                    "color": {
                        "field": "strategy",
                        "type": "nominal",
                        "title": "Strategy",
                        "legend": None,
                    },
                    "tooltip": [
                        {"field": "strategy", "type": "nominal", "title": "Strategy"},
                        {
                            "field": "technical_name",
                            "type": "nominal",
                            "title": "Competitive term",
                        },
                        {
                            "field": "first_ko_win_rate",
                            "type": "quantitative",
                            "title": "Win after first KO",
                            "format": ".1%",
                        },
                        {
                            "field": "first_ko_rate",
                            "type": "quantitative",
                            "title": "Takes first KO",
                            "format": ".1%",
                        },
                        {
                            "field": "first_ko_teams",
                            "type": "quantitative",
                            "title": "First-KO teams",
                        },
                    ],
                },
            },
            {
                "mark": {"type": "text", "align": "left", "dx": 9, "fontWeight": 600},
                "encoding": {
                    "x": {"field": "first_ko_rate", "type": "quantitative"},
                    "y": {"field": "first_ko_win_rate", "type": "quantitative"},
                    "text": {"field": "strategy", "type": "nominal"},
                    "color": {
                        "field": "strategy",
                        "type": "nominal",
                        "legend": None,
                    },
                },
            },
        ],
        "config": {"view": {"stroke": None}},
    }
    st.vega_lite_chart(spec=spec, width="stretch", theme=None)


def strategy_recovery_chart(frame: pl.DataFrame) -> None:
    """Relate first-KO acquisition to recovery after losing it."""
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"values": frame.to_dicts()},
        "transform": [
            {
                "calculate": "datum.team_sides - datum.first_ko_teams",
                "as": "lost_first_ko_teams",
            },
            {
                "calculate": "1 - datum.first_ko_rate",
                "as": "lost_first_ko_rate",
            },
        ],
        "height": 360,
        "layer": [
            {
                "mark": {
                    "type": "rule",
                    "strokeDash": [6, 5],
                    "strokeWidth": 2,
                    "color": "#d9283b",
                },
                "encoding": {"y": {"datum": 0.5}},
            },
            {
                "mark": {"type": "point", "filled": True, "opacity": 0.9},
                "encoding": {
                    "x": {
                        "field": "lost_first_ko_rate",
                        "type": "quantitative",
                        "title": "How often the strategy loses the first KO",
                        "axis": {"format": ".0%"},
                        "scale": {"zero": False, "nice": True},
                    },
                    "y": {
                        "field": "without_first_ko_win_rate",
                        "type": "quantitative",
                        "title": "Win rate after losing the first KO",
                        "axis": {"format": ".0%"},
                        "scale": {"zero": False, "nice": True},
                    },
                    "size": {
                        "field": "lost_first_ko_teams",
                        "type": "quantitative",
                        "title": "Lost-first-KO team sides",
                        "scale": {"range": [100, 650]},
                    },
                    "color": {
                        "field": "strategy",
                        "type": "nominal",
                        "title": "Strategy",
                        "legend": None,
                    },
                    "tooltip": [
                        {"field": "strategy", "type": "nominal", "title": "Strategy"},
                        {
                            "field": "lost_first_ko_rate",
                            "type": "quantitative",
                            "title": "Loses first KO",
                            "format": ".1%",
                        },
                        {
                            "field": "lost_first_ko_teams",
                            "type": "quantitative",
                            "title": "Lost-first-KO teams",
                        },
                        {
                            "field": "without_first_ko_win_rate",
                            "type": "quantitative",
                            "title": "Win rate",
                            "format": ".1%",
                        },
                    ],
                },
            },
            {
                "mark": {"type": "text", "align": "left", "dx": 9, "fontWeight": 600},
                "encoding": {
                    "x": {"field": "lost_first_ko_rate", "type": "quantitative"},
                    "y": {
                        "field": "without_first_ko_win_rate",
                        "type": "quantitative",
                    },
                    "text": {"field": "strategy", "type": "nominal"},
                    "color": {
                        "field": "strategy",
                        "type": "nominal",
                        "legend": None,
                    },
                },
            },
        ],
        "config": {"view": {"stroke": None}},
    }
    st.vega_lite_chart(spec=spec, width="stretch", theme=None)


def _strategy_outcome_by_turn_chart(
    frame: pl.DataFrame,
    y_title: str,
    sample_title: str,
) -> None:
    """Show a strategy outcome rate by battle-length band."""
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"values": frame.to_dicts()},
        "height": 380,
        "layer": [
            {
                "mark": {"type": "line", "strokeWidth": 2.5},
                "encoding": {
                    "x": {
                        "field": "turn_band",
                        "type": "ordinal",
                        "title": "Battle length",
                        "sort": [
                            "Turns 1–5",
                            "Turns 6–10",
                            "Turns 11–15",
                            "Turns 16–20",
                            "Turns 21–30",
                            "Turns 31–40",
                            "Turn 41+",
                        ],
                        "axis": {"labelAngle": -30},
                    },
                    "y": {
                        "field": "win_rate",
                        "type": "quantitative",
                        "title": y_title,
                        "axis": {"format": ".0%"},
                        "scale": {"domainMin": 0, "nice": True},
                    },
                    "color": {
                        "field": "strategy",
                        "type": "nominal",
                        "title": "Strategy",
                    },
                },
            },
            {
                "mark": {"type": "point", "filled": True, "strokeWidth": 1},
                "encoding": {
                    "x": {
                        "field": "turn_band",
                        "type": "ordinal",
                        "sort": [
                            "Turns 1–5",
                            "Turns 6–10",
                            "Turns 11–15",
                            "Turns 16–20",
                            "Turns 21–30",
                            "Turns 31–40",
                            "Turn 41+",
                        ],
                    },
                    "y": {"field": "win_rate", "type": "quantitative"},
                    "color": {"field": "strategy", "type": "nominal"},
                    "size": {
                        "field": "matches",
                        "type": "quantitative",
                        "title": sample_title,
                        "scale": {"range": [55, 240]},
                    },
                    "tooltip": [
                        {"field": "strategy", "type": "nominal", "title": "Strategy"},
                        {"field": "turn_band", "type": "nominal", "title": "Battle length"},
                        {
                            "field": "matches",
                            "type": "quantitative",
                            "title": sample_title,
                        },
                        {"field": "wins", "type": "quantitative", "title": "Wins"},
                        {
                            "field": "win_rate",
                            "type": "quantitative",
                            "title": "Win rate",
                            "format": ".1%",
                        },
                    ],
                },
            },
        ],
        "config": {"view": {"stroke": None}},
    }
    st.vega_lite_chart(spec=spec, width="stretch", theme=None)


def first_ko_conversion_by_turn_chart(frame: pl.DataFrame) -> None:
    """Show first-KO conversion by strategy and battle-length band."""
    _strategy_outcome_by_turn_chart(
        frame,
        "Win rate after taking first KO",
        "First-KO team sides",
    )


def recovery_by_turn_chart(frame: pl.DataFrame) -> None:
    """Show recovery win rate by strategy and battle-length band."""
    _strategy_outcome_by_turn_chart(
        frame,
        "Win rate after losing first KO",
        "Lost-first-KO team sides",
    )


def tied_strategy_chart(frame: pl.DataFrame) -> None:
    """Relate tied-KO battle length to strategy win rate."""
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"values": frame.to_dicts()},
        "height": 360,
        "layer": [
            {
                "mark": {
                    "type": "rule",
                    "strokeDash": [6, 5],
                    "strokeWidth": 2,
                    "color": "#d9283b",
                },
                "encoding": {"y": {"datum": 0.5}},
            },
            {
                "mark": {"type": "point", "filled": True, "opacity": 0.9},
                "encoding": {
                    "x": {
                        "field": "average_turns",
                        "type": "quantitative",
                        "title": "Average battle length (turns)",
                        "scale": {"zero": False, "nice": True},
                    },
                    "y": {
                        "field": "win_rate",
                        "type": "quantitative",
                        "title": "Win rate in tied-KO battles",
                        "axis": {"format": ".0%"},
                        "scale": {"zero": False, "nice": True},
                    },
                    "size": {
                        "field": "team_sides",
                        "type": "quantitative",
                        "title": "Team sides",
                        "scale": {"range": [100, 650]},
                    },
                    "color": {
                        "field": "strategy",
                        "type": "nominal",
                        "title": "Strategy",
                        "legend": None,
                    },
                    "tooltip": [
                        {"field": "strategy", "type": "nominal", "title": "Strategy"},
                        {"field": "team_sides", "type": "quantitative", "title": "Team sides"},
                        {
                            "field": "average_turns",
                            "type": "quantitative",
                            "title": "Average turns",
                            "format": ".1f",
                        },
                        {
                            "field": "win_rate",
                            "type": "quantitative",
                            "title": "Win rate",
                            "format": ".1%",
                        },
                    ],
                },
            },
            {
                "mark": {"type": "text", "align": "left", "dx": 9, "fontWeight": 600},
                "encoding": {
                    "x": {"field": "average_turns", "type": "quantitative"},
                    "y": {"field": "win_rate", "type": "quantitative"},
                    "text": {"field": "strategy", "type": "nominal"},
                    "color": {
                        "field": "strategy",
                        "type": "nominal",
                        "legend": None,
                    },
                },
            },
        ],
        "config": {"view": {"stroke": None}},
    }
    st.vega_lite_chart(spec=spec, width="stretch", theme=None)


def usage_bar_chart(stats: pl.DataFrame) -> None:
    top_usage = stats.head(18)
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {
            "values": top_usage.select([
                "pokemon", "usage_rate_pct", "appearances", "win_rate"
            ]).to_dicts()
        },
        "height": 500,
        "mark": {"type": "bar", "cornerRadiusEnd": 5},
        "encoding": {
            "y": {
                "field": "pokemon",
                "type": "nominal",
                "sort": "-x",
                "title": None,
            },
            "x": {
                "field": "usage_rate_pct",
                "type": "quantitative",
                "title": "Share of teams (%)",
            },
            "color": {
                "field": "win_rate",
                "type": "quantitative",
                "title": "Win rate",
                "scale": {
                    "domain": [0.35, 0.5, 0.65],
                    "range": ["#55c9ff", "#ffd84d", "#d9283b"],
                },
            },
            "tooltip": [
                {"field": "pokemon", "type": "nominal", "title": "Pokémon"},
                {
                    "field": "usage_rate_pct",
                    "type": "quantitative",
                    "title": "Usage",
                    "format": ".1f",
                },
                {
                    "field": "win_rate",
                    "type": "quantitative",
                    "title": "Win rate",
                    "format": ".1%",
                },
                {"field": "appearances", "type": "quantitative", "title": "Teams"},
            ],
        },
        "config": {"view": {"stroke": None}},
    }
    st.vega_lite_chart(spec=spec, width="stretch", theme=None)


def usage_win_scatter(
    stats: pl.DataFrame,
    minimum_appearances: int = 10,
) -> None:
    chart_data = stats.filter(pl.col("appearances") >= minimum_appearances)
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {
            "values": chart_data.select([
                "pokemon",
                "usage_rate_pct",
                "win_rate",
                "appearances",
                "win_rate_low",
                "avg_rating",
            ]).to_dicts()
        },
        "height": 500,
        "layer": [
            {
                "mark": {"type": "rule", "strokeDash": [5, 5], "color": "#4f6259"},
                "encoding": {"y": {"datum": 0.5}},
            },
            {
                "mark": {
                    "type": "circle",
                    "opacity": 0.76,
                    "stroke": "white",
                    "strokeWidth": 1,
                },
                "encoding": {
                    "x": {
                        "field": "usage_rate_pct",
                        "type": "quantitative",
                        "title": "Share of teams (%)",
                    },
                    "y": {
                        "field": "win_rate",
                        "type": "quantitative",
                        "title": "Observed win rate",
                        "axis": {"format": ".0%"},
                        "scale": {"domain": [0.2, 0.8]},
                    },
                    "size": {
                        "field": "appearances",
                        "type": "quantitative",
                        "title": "Teams",
                        "scale": {"range": [35, 850]},
                    },
                    "color": {
                        "field": "win_rate_low",
                        "type": "quantitative",
                        "title": "95% lower bound",
                        "scale": {
                            "domain": [0.25, 0.5, 0.75],
                            "range": ["#55c9ff", "#ffd84d", "#d9283b"],
                        },
                    },
                    "tooltip": [
                        {"field": "pokemon", "type": "nominal", "title": "Pokémon"},
                        {
                            "field": "usage_rate_pct",
                            "type": "quantitative",
                            "title": "Usage",
                            "format": ".1f",
                        },
                        {
                            "field": "win_rate",
                            "type": "quantitative",
                            "title": "Win rate",
                            "format": ".1%",
                        },
                        {
                            "field": "win_rate_low",
                            "type": "quantitative",
                            "title": "95% low",
                            "format": ".1%",
                        },
                        {"field": "appearances", "type": "quantitative", "title": "Teams"},
                    ],
                },
            },
        ],
        "config": {"view": {"stroke": None}},
    }
    st.vega_lite_chart(spec=spec, width="stretch", theme=None)


def simple_bar_chart(
    frame: pl.DataFrame,
    category: str,
    value: str,
    title: str,
    color: str,
    sort_order: list[str] | None = None,
    category_title: str = "Group",
) -> None:
    category_encoding = {"field": category, "type": "nominal", "title": None}
    values = frame.to_dicts()
    if sort_order is not None:
        order_by_category = {label: index for index, label in enumerate(sort_order)}
        for row in values:
            row["_category_order"] = order_by_category.get(row.get(category), len(sort_order))
        category_encoding["sort"] = {
            "field": "_category_order",
            "op": "min",
            "order": "ascending",
        }

    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"values": values},
        "height": 300,
        "mark": {
            "type": "bar",
            "cornerRadiusTopLeft": 4,
            "cornerRadiusTopRight": 4,
        },
        "encoding": {
            "x": category_encoding,
            "y": {"field": value, "type": "quantitative", "title": title},
            "color": {"value": color},
            "tooltip": [
                {"field": category, "type": "nominal", "title": category_title},
                {"field": value, "type": "quantitative", "title": title},
            ],
        },
        "config": {"view": {"stroke": None}},
    }
    st.vega_lite_chart(spec=spec, width="stretch", theme=None)


def pokemon_trend_chart(trend: pl.DataFrame) -> None:
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"values": trend.to_dicts()},
        "height": 340,
        "mark": {"type": "line", "point": True, "strokeWidth": 3},
        "encoding": {
            "x": {"field": "date", "type": "temporal", "title": None},
            "y": {
                "field": "usage_rate_pct",
                "type": "quantitative",
                "title": "Share of teams (%)",
            },
            "color": {"value": "#d9283b"},
            "tooltip": [
                {"field": "date", "type": "temporal", "title": "Date"},
                {
                    "field": "usage_rate_pct",
                    "type": "quantitative",
                    "title": "Usage",
                    "format": ".1f",
                },
                {"field": "appearances", "type": "quantitative", "title": "Teams"},
                {
                    "field": "win_rate",
                    "type": "quantitative",
                    "title": "Win rate",
                    "format": ".1%",
                },
            ],
        },
        "config": {"view": {"stroke": None}},
    }
    st.vega_lite_chart(spec=spec, width="stretch", theme=None)

"""Reusable Streamlit presentation components."""

from __future__ import annotations

from datetime import UTC, datetime
from html import escape

import polars as pl
import streamlit as st

from showdown_app.analytics import (
    match_profile_url,
    player_profile_url,
    pokemon_profile_url,
)
from showdown_app.config import TierConfig
from showdown_app.data_source import TierDataset
from showdown_pipeline.strategy import classify_team_strategy, observed_moves_by_species


def apply_theme() -> None:
    st.markdown(
        """
        <style>
          :root {
            --dex-red: #d9283b;
            --dex-red-bright: #ee3d4f;
            --dex-red-dark: #89101d;
            --dex-red-deep: #4e0910;
            --screen: #e7f1dc;
            --screen-deep: #b9d2ad;
            --screen-dark: #173a32;
            --screen-grid: rgba(31, 73, 62, .08);
            --yellow: #ffd84d;
            --blue: #55c9ff;
            --green: #46d17d;
            --ink: #18231f;
            --muted: #53645d;
            --line: #71837b;
            --steel: #d5d9d6;
            --surface: rgba(247, 250, 239, .94);
          }
          html, body, [class*="st-"] {
            font-family: "Trebuchet MS", "Arial Narrow", sans-serif;
          }
          .material-symbols-rounded,
          .material-symbols-outlined,
          .material-icons,
          [data-testid="stIconMaterial"] {
            font-family: "Material Symbols Rounded", "Material Symbols Outlined", "Material Icons" !important;
            font-size: 1.5rem !important;
            font-weight: normal !important;
            font-style: normal !important;
            line-height: 1 !important;
            letter-spacing: normal !important;
            text-transform: none !important;
            white-space: nowrap !important;
            word-wrap: normal !important;
            direction: ltr !important;
            font-feature-settings: "liga" !important;
            -webkit-font-feature-settings: "liga" !important;
            -webkit-font-smoothing: antialiased;
          }
          /* Streamlit can briefly render the ligature text before its icon font loads. */
          [data-testid="stSidebar"][aria-expanded="true"] [data-testid="stIconMaterial"],
          [data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] {
            font-size: 0 !important;
          }
          [data-testid="stSidebar"][aria-expanded="true"] [data-testid="stIconMaterial"]::after {
            content: "«";
            font-family: Arial, sans-serif !important;
            font-size: 1.5rem !important;
          }
          [data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"]::after {
            content: "»";
            font-family: Arial, sans-serif !important;
            font-size: 1.75rem !important;
            font-weight: 900 !important;
            color: var(--screen-dark) !important;
          }
          [data-testid="stSidebarCollapseButton"] button,
          [data-testid="stExpandSidebarButton"],
          [data-testid="stExpandSidebarButton"] button {
            width: 2.6rem !important;
            height: 2.6rem !important;
            min-width: 2.6rem !important;
            min-height: 2.6rem !important;
            padding: 0 !important;
            background: var(--yellow) !important;
            border: 3px solid var(--screen-dark) !important;
            border-radius: .65rem !important;
            box-shadow: 0 4px 0 var(--dex-red-dark), 0 0 14px rgba(255, 216, 77, .7) !important;
          }
          [data-testid="stSidebarCollapseButton"] [data-testid="stIconMaterial"]::after {
            color: var(--screen-dark) !important;
            font-size: 1.75rem !important;
            font-weight: 900 !important;
          }
          [data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"]::after {
            color: var(--screen-dark) !important;
            font-size: 1.9rem !important;
            font-weight: 900 !important;
          }
          .stApp {
            background:
              radial-gradient(circle at 12% 4%, rgba(85, 201, 255, .18), transparent 18rem),
              radial-gradient(circle at 88% 90%, rgba(217, 40, 59, .2), transparent 24rem),
              repeating-linear-gradient(
                135deg,
                #171b1d 0,
                #171b1d 20px,
                #1d2225 20px,
                #1d2225 40px
              );
            color: var(--ink);
          }
          [data-testid="stHeader"] { background: transparent; }
          .block-container {
            max-width: 1480px;
            margin-top: 1.2rem;
            padding: 2rem 2.2rem 4rem;
            padding-bottom: 4rem;
            background:
              linear-gradient(var(--screen-grid) 1px, transparent 1px),
              linear-gradient(90deg, var(--screen-grid) 1px, transparent 1px),
              linear-gradient(155deg, #f1f7e9 0%, var(--screen) 64%, #d8e7cf 100%);
            background-size: 24px 24px, 24px 24px, auto;
            border: 18px solid var(--dex-red);
            border-radius: 2.15rem;
            box-shadow:
              0 0 0 5px var(--dex-red-dark),
              0 28px 60px rgba(0, 0, 0, .45),
              inset 0 0 0 4px rgba(23, 58, 50, .28),
              inset 0 0 45px rgba(52, 91, 76, .13);
          }
          [data-testid="stSidebar"] {
            background:
              linear-gradient(
                165deg,
                var(--dex-red-bright),
                var(--dex-red) 45%,
                var(--dex-red-dark)
              );
            border-right: 5px solid var(--dex-red-deep);
            box-shadow: inset -8px 0 18px rgba(77, 6, 15, .24);
          }
          [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
          [data-testid="stSidebar"] label,
          [data-testid="stSidebar"] .stCaption {
            color: #fff4ed;
          }
          .dex-sidebar-brand {
            padding: .9rem .85rem 1.1rem;
            background: rgba(78, 9, 16, .28);
            border: 2px solid rgba(255, 255, 255, .18);
            border-radius: 1.1rem;
            box-shadow: inset 0 0 18px rgba(78, 9, 16, .26);
          }
          .brand-lights, .dex-hardware {
            display: flex;
            align-items: center;
            gap: .55rem;
          }
          .brand-light, .hardware-light {
            display: inline-block;
            width: .78rem;
            height: .78rem;
            border: 2px solid rgba(255, 255, 255, .72);
            border-radius: 50%;
            box-shadow: 0 0 0 2px rgba(71, 7, 14, .52), inset 0 0 5px rgba(255,255,255,.7);
          }
          .brand-light.blue, .hardware-light.blue {
            width: 2.4rem;
            height: 2.4rem;
            background: radial-gradient(
              circle at 35% 28%,
              #fff 0 8%,
              #91e7ff 10% 25%,
              #31aee7 55%,
              #12648e 100%
            );
            box-shadow: 0 0 0 4px #e9ece5, 0 0 0 7px #6d1119, 0 0 18px rgba(85,201,255,.76);
          }
          .brand-light.red, .hardware-light.red { background: #ff5e66; }
          .brand-light.yellow, .hardware-light.yellow { background: var(--yellow); }
          .brand-light.green, .hardware-light.green { background: var(--green); }
          .brand-kicker {
            margin-top: 1.15rem;
            color: #ffd9d1;
            font: 700 .67rem/1.2 ui-monospace, "Courier New", monospace;
            letter-spacing: .15em;
          }
          .brand-title {
            margin-top: .25rem;
            color: #fff;
            font: 900 1.42rem/1 ui-monospace, "Courier New", monospace;
            letter-spacing: -.04em;
            text-shadow: 2px 2px 0 var(--dex-red-deep);
          }
          .brand-subtitle {
            margin-top: .55rem;
            color: #ffe4dc;
            font-size: .78rem;
            line-height: 1.35;
          }
          [data-testid="stSidebar"] [role="radiogroup"] label {
            margin: .25rem 0;
            padding: .5rem .6rem;
            background: rgba(74, 8, 15, .42);
            border: 1px solid rgba(255, 255, 255, .18);
            border-radius: .55rem;
            transition: background .15s ease, transform .15s ease;
          }
          [data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background: rgba(74, 8, 15, .68);
            transform: translateX(2px);
          }
          [data-testid="stSidebar"] [data-baseweb="select"] > div,
          [data-testid="stSidebar"] [data-testid="stSlider"] {
            border-radius: .65rem;
          }
          [data-testid="stSidebar"] [data-baseweb="select"] > div {
            background: #f5f0d9;
            border: 2px solid var(--dex-red-deep);
          }
          [data-testid="stSidebar"] [data-baseweb="select"] * { color: var(--ink); }
          [data-testid="stSidebar"] hr {
            border-top: 2px dashed rgba(255, 255, 255, .35);
          }
          .hero {
            position: relative;
            overflow: hidden;
            color: var(--ink);
            background: linear-gradient(145deg, #f24655, var(--dex-red) 55%, #a91625);
            border: 4px solid var(--dex-red-deep);
            border-radius: 1.45rem;
            padding: 1rem;
            margin-bottom: 1.4rem;
            box-shadow: 0 12px 0 #6e0c17, 0 22px 30px rgba(49, 15, 18, .24);
          }
          .dex-hardware {
            min-height: 3.45rem;
            padding: .2rem .65rem .75rem;
          }
          .hardware-id {
            margin-left: auto;
            color: #ffe9df;
            font: 700 .68rem/1 ui-monospace, "Courier New", monospace;
            letter-spacing: .15em;
          }
          .dex-screen {
            position: absolute;
            inset: auto;
          }
          .hero .dex-screen {
            position: relative;
            overflow: hidden;
            padding: clamp(1.55rem, 4vw, 3rem);
            background:
              linear-gradient(rgba(35, 79, 65, .055) 1px, transparent 1px),
              linear-gradient(90deg, rgba(35, 79, 65, .055) 1px, transparent 1px),
              linear-gradient(145deg, #eff7dc, #cce1bb);
            background-size: 18px 18px, 18px 18px, auto;
            border: 8px solid #30383a;
            border-radius: 1rem .95rem 1.8rem .95rem;
            box-shadow: inset 0 0 28px rgba(22, 55, 45, .24), 0 0 0 3px #aeb8b6;
          }
          .hero .dex-screen::after {
            content: "";
            pointer-events: none;
            position: absolute;
            inset: 0;
            background: repeating-linear-gradient(
              0deg,
              transparent 0,
              transparent 3px,
              rgba(22, 58, 49, .035) 3px,
              rgba(22, 58, 49, .035) 4px
            );
          }
          .screen-status {
            position: relative;
            z-index: 1;
            display: flex;
            justify-content: space-between;
            gap: 1rem;
            padding-bottom: .65rem;
            border-bottom: 2px solid rgba(23, 58, 50, .3);
            color: #31584b;
            font: 700 .67rem/1 ui-monospace, "Courier New", monospace;
            letter-spacing: .13em;
          }
          .screen-online { color: #087a43; }
          .console-controls {
            display: flex;
            align-items: center;
            gap: .8rem;
            min-height: 3.1rem;
            padding: .95rem .7rem .15rem;
          }
          .speaker-grille {
            width: 7rem;
            height: 1.35rem;
            opacity: .7;
            background: repeating-linear-gradient(
              0deg,
              transparent 0 3px,
              var(--dex-red-deep) 3px 5px
            );
          }
          .control-key {
            width: 2.4rem;
            height: .72rem;
            border: 2px solid var(--dex-red-deep);
            border-radius: 999px;
            box-shadow: inset 0 -2px 0 rgba(0,0,0,.25);
          }
          .control-key.yellow { margin-left: auto; background: var(--yellow); }
          .control-key.green { background: var(--green); }
          .control-disc {
            width: 2.25rem;
            height: 2.25rem;
            border: 3px solid #111719;
            border-radius: 50%;
            background: radial-gradient(circle at 35% 30%, #546063, #151a1c 68%);
            box-shadow: 0 3px 0 #090b0c;
          }
          .hero h1 {
            position: relative;
            z-index: 1;
            color: var(--screen-dark);
            font-family: ui-monospace, "Courier New", monospace;
            font-size: clamp(2.15rem, 5vw, 4.05rem);
            font-weight: 950;
            line-height: .94;
            letter-spacing: -.075em;
            max-width: 860px;
            margin: .65rem 0 .95rem;
            text-transform: uppercase;
            text-shadow: 2px 2px 0 rgba(255,255,255,.5);
          }
          .hero p {
            position: relative;
            z-index: 1;
            color: #294b40;
            font-size: 1.08rem;
            line-height: 1.62;
            max-width: 780px;
            margin: 0;
          }
          .eyebrow {
            position: relative;
            z-index: 1;
            color: var(--dex-red-dark);
            font: 800 .72rem/1.2 ui-monospace, "Courier New", monospace;
            letter-spacing: .15em;
            text-transform: uppercase;
            margin-top: 1.15rem;
          }
          .context-strip {
            position: relative;
            z-index: 1;
            display: flex;
            flex-wrap: wrap;
            gap: .65rem;
            margin-top: 1.2rem;
          }
          .context-chip {
            color: #effbe9;
            background: var(--screen-dark);
            border: 2px solid #0e2721;
            border-radius: .35rem;
            padding: .42rem .72rem;
            font: 700 .76rem/1.2 ui-monospace, "Courier New", monospace;
            box-shadow: inset 0 -2px 0 rgba(0,0,0,.25);
          }
          div[data-testid="stMetric"] {
            background:
              linear-gradient(rgba(31, 73, 62, .06) 1px, transparent 1px),
              linear-gradient(135deg, #ecf6df, #cfdfc5);
            background-size: 10px 10px, auto;
            border: 3px solid #263631;
            border-radius: .55rem;
            padding: 1rem 1.1rem;
            box-shadow: 0 5px 0 #7e9186, inset 0 0 15px rgba(23, 58, 50, .1);
          }
          div[data-testid="stMetricLabel"] {
            color: #40554d;
            min-height: 2.1rem;
            font: 800 .64rem/1.2 ui-monospace, "Courier New", monospace;
            letter-spacing: .055em;
            text-transform: uppercase;
            white-space: normal;
          }
          div[data-testid="stMetricValue"] {
            color: var(--screen-dark);
            font-family: ui-monospace, "Courier New", monospace;
            font-size: clamp(1.25rem, 2.1vw, 2rem);
            font-weight: 900;
            line-height: 1.05;
            overflow: visible;
            white-space: nowrap;
          }
          div[data-testid="stMetricValue"] > div {
            font-size: inherit;
            overflow: visible;
            text-overflow: clip;
          }
          .block-container h2 {
            display: flex;
            align-items: center;
            gap: .65rem;
            margin-top: 2.45rem;
            padding-bottom: .55rem;
            color: var(--screen-dark);
            border-bottom: 4px solid var(--screen-dark);
            font-family: ui-monospace, "Courier New", monospace;
            font-weight: 900;
            letter-spacing: -.035em;
            text-transform: uppercase;
          }
          .block-container h3 {
            color: #2a463d;
            font-family: ui-monospace, "Courier New", monospace;
            font-weight: 850;
          }
          .block-container h3::before { content: "▸ "; color: var(--dex-red); }
          .insight-card {
            display: block;
            min-height: 11rem;
            color: var(--ink) !important;
            text-decoration: none !important;
            background: linear-gradient(145deg, #fffdf0, #e8efda);
            border: 3px solid #263631;
            border-left: 10px solid var(--dex-red);
            border-radius: .55rem;
            padding: 1.15rem;
            box-shadow: 0 6px 0 #7e9186;
            transition: transform .16s ease, box-shadow .16s ease, border-color .16s ease;
          }
          .insight-card:hover {
            transform: translateY(-3px);
            border-left-color: var(--yellow);
            box-shadow: 0 9px 0 #596b62;
          }
          .insight-label {
            color: var(--dex-red-dark);
            font: 850 .68rem/1.2 ui-monospace, "Courier New", monospace;
            letter-spacing: .11em;
            text-transform: uppercase;
          }
          .insight-title {
            font-size: 1.38rem;
            font-weight: 850;
            letter-spacing: -.025em;
            margin: .55rem 0 .35rem;
          }
          .insight-copy { color: var(--muted); line-height: 1.52; }
          .insight-link { color: var(--dex-red-dark); font-weight: 800; margin-top: .7rem; }
          .section-intro {
            color: #465b53;
            max-width: 850px;
            font-size: 1.02rem;
            line-height: 1.65;
            margin-top: -.45rem;
            margin-bottom: 1.2rem;
          }
          .compact-context {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            padding: .8rem 1rem;
            margin-bottom: .7rem;
            color: #eaffdd;
            background: var(--screen-dark);
            border: 3px solid #0b241d;
            border-left: 9px solid var(--dex-red);
            border-radius: .5rem;
            box-shadow: 0 4px 0 #789084;
          }
          .compact-kicker {
            color: #9bd9b1;
            font: 800 .64rem/1.2 ui-monospace, "Courier New", monospace;
            letter-spacing: .12em;
          }
          .compact-title {
            margin-top: .2rem;
            font-weight: 850;
          }
          .compact-facts {
            display: flex;
            flex-wrap: wrap;
            justify-content: flex-end;
            gap: .4rem;
            color: #fff2a8;
            font: 750 .72rem/1.2 ui-monospace, "Courier New", monospace;
            text-transform: uppercase;
          }
          .compact-facts span {
            padding: .28rem .45rem;
            border: 1px solid #668878;
            border-radius: .25rem;
          }
          .primary-placeholder {
            padding: 1.5rem 1.7rem;
            margin: .8rem 0 1.5rem;
            color: #efffe5;
            background: linear-gradient(135deg, rgba(23,58,50,.98), rgba(42,88,71,.96));
            border: 4px solid #0b241d;
            border-left: 12px solid var(--yellow);
            border-radius: .7rem;
            box-shadow: 0 7px 0 #789084;
          }
          .primary-placeholder-kicker {
            color: #ffe878;
            font: 850 .7rem/1.2 ui-monospace, "Courier New", monospace;
            letter-spacing: .14em;
          }
          .primary-placeholder h2 {
            margin: .55rem 0 .5rem;
            color: #fffdf0;
            font-size: clamp(1.7rem, 3vw, 2.7rem);
          }
          .primary-placeholder p {
            max-width: 760px;
            margin: 0;
            color: #d7f0d2;
            line-height: 1.6;
          }
          .primary-placeholder-status {
            display: inline-block;
            margin-top: 1.1rem;
            padding: .45rem .65rem;
            color: #173a32;
            background: var(--yellow);
            border: 2px solid #fff2a8;
            border-radius: .3rem;
            font: 850 .7rem/1.2 ui-monospace, "Courier New", monospace;
            letter-spacing: .08em;
          }
          .player-snapshot {
            padding: 1.15rem 1.25rem 1.3rem;
            margin: .8rem 0 1.3rem;
            color: #efffe5;
            background: linear-gradient(145deg, #173a32, #2a5847);
            border: 4px solid #0b241d;
            border-left: 10px solid var(--yellow);
            border-radius: .7rem;
            box-shadow: 0 7px 0 #789084;
          }
          .snapshot-heading {
            display: flex;
            align-items: start;
            justify-content: space-between;
            gap: 1rem;
          }
          .snapshot-heading h2 { margin: .2rem 0 0; color: #fffdf0; }
          .snapshot-heading a {
            color: #173a32;
            background: var(--yellow);
            border: 2px solid #fff2a8;
            border-radius: .28rem;
            padding: .42rem .55rem;
            font: 850 .68rem/1 ui-monospace, "Courier New", monospace;
            text-decoration: none;
          }
          .snapshot-kicker, .snapshot-label {
            color: #9bd9b1;
            font: 850 .66rem/1.2 ui-monospace, "Courier New", monospace;
            letter-spacing: .12em;
          }
          .snapshot-stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: .65rem;
            margin: 1rem 0;
          }
          .snapshot-stats div {
            padding: .65rem .75rem;
            background: rgba(255,255,255,.08);
            border: 1px solid #668878;
            border-radius: .35rem;
          }
          .snapshot-stats span, .snapshot-panel small {
            display: block;
            color: #b9d9bd;
            font: 750 .62rem/1.2 ui-monospace, "Courier New", monospace;
            letter-spacing: .08em;
          }
          .snapshot-stats strong { display: block; margin-top: .22rem; color: #fffdf0; font-size: 1.5rem; }
          .snapshot-section { margin: .75rem 0 1.1rem; }
          .snapshot-label { display: flex; justify-content: space-between; margin-bottom: .4rem; }
          .split-bar { display: flex; height: .75rem; gap: 3px; }
          .split-bar i, .split-bar b { display: block; background: var(--green); border-radius: .2rem; }
          .split-bar b { background: var(--dex-red-bright); }
          .snapshot-columns { display: grid; grid-template-columns: 1fr 1fr; gap: .8rem; }
          .snapshot-panel { padding: .8rem; background: rgba(0,0,0,.12); border: 1px solid #668878; border-radius: .35rem; }
          .snapshot-timing { margin-top: .8rem; }
          .snapshot-big { margin-top: .45rem; color: #fffdf0; font-size: 1.25rem; font-weight: 850; }
          .snapshot-panel small { margin: .12rem 0 .5rem; }
          .mini-bar { height: .55rem; margin-top: .65rem; background: rgba(255,255,255,.14); border-radius: .2rem; overflow: hidden; }
          .mini-bar i { display: block; height: 100%; background: var(--green); border-radius: .2rem; }
          .mini-bar i.loss { background: var(--dex-red-bright); }
          .bar-row { display: grid; grid-template-columns: 3.4rem 1fr 2rem; align-items: center; gap: .45rem; margin: .7rem 0; color: #eaffdd; font: 750 .67rem/1 ui-monospace, "Courier New", monospace; }
          .bar-row i { display: block; height: .7rem; background: var(--green); border-radius: .2rem; }
          .bar-row i.loss { background: var(--dex-red-bright); }
          .bar-row b { text-align: right; color: #fffdf0; }
          .snapshot-action { margin-top: .8rem; padding: .7rem .8rem; color: #173a32; background: var(--yellow); border-radius: .35rem; }
          .snapshot-action span { display: block; font: 850 .62rem/1.2 ui-monospace, "Courier New", monospace; letter-spacing: .1em; }
          .snapshot-action strong { display: block; margin-top: .25rem; font-size: .92rem; }
          .snapshot-watch { margin-top: .8rem; padding: .8rem; background: rgba(0,0,0,.16); border: 2px solid var(--yellow); border-radius: .35rem; }
          .snapshot-watch-neutral { border-color: #668878; }
          .watch-neutral-title { margin-top: .45rem; color: #fffdf0; font-size: 1.05rem; font-weight: 800; }
          .watch-meta { margin: .25rem 0 .65rem; color: #fff2a8; font: 750 .66rem/1.2 ui-monospace, "Courier New", monospace; }
          .empty-coach-state { display: flex; align-items: center; gap: .8rem; padding: 1rem; margin: .8rem 0 1.3rem; color: #365149; background: rgba(255,255,255,.35); border: 2px dashed #789084; border-radius: .5rem; }
          .empty-coach-state span { display: block; margin-top: .18rem; color: #60736a; font-size: .85rem; }
          .empty-coach-icon { display: grid; place-items: center; width: 2rem; height: 2rem; color: #fffdf0; background: var(--dex-red); border-radius: 50%; font-weight: 900; }
          .tool-tile { display: block; min-height: 4.4rem; padding: .8rem; color: #1d342d !important; background: #eef5e4; border: 3px solid #304a40; border-bottom: 6px solid #789084; border-radius: .45rem; text-decoration: none !important; }
          .tool-tile:hover { background: var(--yellow); transform: translateY(-2px); }
          .tool-tile span { display: block; color: var(--dex-red-dark); font: 850 .6rem/1.2 ui-monospace, "Courier New", monospace; letter-spacing: .12em; }
          .tool-tile strong { display: block; margin-top: .55rem; font-size: .95rem; }
          .coach-report { padding: 1rem 1.15rem 1.2rem; color: #efffe5; background: linear-gradient(145deg, #173a32, #2a5847); border: 4px solid #0b241d; border-left: 10px solid var(--yellow); border-radius: .7rem; box-shadow: 0 7px 0 #789084; }
          .coach-report-head { display: flex; align-items: start; justify-content: space-between; gap: 1rem; }
          .coach-report-head h2 { margin: .2rem 0 0; color: #fffdf0; }
          .coach-report-head a { color: #173a32; background: var(--yellow); border: 2px solid #fff2a8; border-radius: .28rem; padding: .42rem .55rem; font: 850 .68rem/1 ui-monospace, "Courier New", monospace; text-decoration: none; }
          .coach-report-stats { display: flex; gap: .5rem; margin: .85rem 0; color: #fff2a8; font: 800 .7rem/1.2 ui-monospace, "Courier New", monospace; }
          .coach-report-stats span { padding: .3rem .45rem; border: 1px solid #668878; border-radius: .25rem; }
          .diagnostic-heading { margin: .9rem 0 .45rem; color: #fff2a8; font: 850 .68rem/1.2 ui-monospace, "Courier New", monospace; letter-spacing: .14em; }
          .diagnostic-heading-strength { margin-top: 1.1rem; }
          .diagnostic-grid { display: grid; grid-template-columns: 1fr 1fr; gap: .75rem; }
          .diagnostic-card { min-height: 9rem; padding: .8rem; background: rgba(0,0,0,.13); border: 1px solid #668878; border-radius: .35rem; }
          .diagnostic-card strong { display: block; margin: .6rem 0 .3rem; color: #fffdf0; font-size: 1.25rem; }
          .diagnostic-card small { display: block; margin-top: .55rem; color: #b9d9bd; font-size: .7rem; line-height: 1.35; }
          .diagnostic-row { display: grid; grid-template-columns: 8rem 1fr 6.5rem; align-items: center; gap: .45rem; margin: .65rem 0; color: #fffdf0; font-size: .8rem; }
          .diagnostic-row i { display: block; height: .62rem; background: var(--green); border-radius: .2rem; }
          .diagnostic-row i.loss { background: var(--dex-red-bright); }
          .diagnostic-row b { color: #fff2a8; text-align: right; font: 800 .7rem/1 ui-monospace, "Courier New", monospace; }
          .diagnostic-empty { margin-top: 1rem; color: #b9d9bd; font-size: .82rem; }
          .plain-callout {
            background: linear-gradient(135deg, #fff2a8, #ffdc55);
            border: 3px solid #5c4c12;
            border-left: 11px solid var(--dex-red);
            border-radius: .45rem;
            padding: 1rem 1.1rem;
            color: #3e3516;
            line-height: 1.55;
            margin: .8rem 0 1.2rem;
            box-shadow: 0 5px 0 rgba(92, 76, 18, .42);
          }
          .source-badge {
            display: inline-flex;
            align-items: center;
            gap: .45rem;
            color: #eaffdd !important;
            text-decoration: none !important;
            background: var(--screen-dark);
            border: 3px solid #0b241d;
            border-radius: .42rem;
            padding: .4rem .7rem;
            font: 750 .74rem/1.2 ui-monospace, "Courier New", monospace;
            box-shadow: 0 4px 0 #789084;
          }
          .source-badge:visited,
          .source-badge:hover { color: #eaffdd !important; }
          .team-card {
            background: linear-gradient(145deg, #fffdf0, #e8efda);
            border: 3px solid #263631;
            border-radius: .55rem;
            padding: 1rem 1.15rem;
            box-shadow: 0 6px 0 #7e9186;
          }
          .team-card.winner { border-top: 9px solid var(--green); }
          .team-card.runner-up { border-top: 9px solid var(--yellow); }
          .strategy-line {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: .4rem .65rem;
            margin: .7rem 0 .25rem;
          }
          .strategy-pill {
            display: inline-block;
            color: #fff7d2;
            background: var(--screen-dark);
            border: 2px solid #091c17;
            border-radius: 999px;
            padding: .28rem .58rem;
            font: 800 .65rem/1.1 ui-monospace, "Courier New", monospace;
            letter-spacing: .045em;
            text-transform: uppercase;
          }
          .strategy-basis {
            color: #5a6d64;
            font: 700 .67rem/1.2 ui-monospace, "Courier New", monospace;
          }
          .strategy-tags {
            color: var(--dex-red-dark);
            font-size: .76rem;
            font-weight: 800;
            margin-bottom: .35rem;
          }
          .observed-moves {
            margin-top: .8rem;
            padding-top: .65rem;
            border-top: 2px dashed #9bad9f;
            color: #465b53;
            font-size: .78rem;
          }
          .observed-moves strong {
            color: var(--screen-dark);
            font-family: ui-monospace, "Courier New", monospace;
            text-transform: uppercase;
          }
          .nav-note {
            color: #ffe7de !important;
            font-size: .78rem;
            line-height: 1.5;
          }
          div[data-testid="stDataFrame"],
          div[data-testid="stVegaLiteChart"] {
            overflow: hidden;
            background: rgba(250, 252, 239, .72);
            border: 3px solid #263631;
            border-radius: .6rem;
            box-shadow: 0 6px 0 #7e9186;
          }
          div[data-testid="stDataFrame"] { padding: .2rem; }
          [data-testid="stExpander"] {
            background: rgba(250, 252, 239, .72);
            border: 2px solid #52655c;
            border-radius: .5rem;
          }
          [data-testid="stProgress"] > div > div > div > div {
            background-color: var(--dex-red);
          }
          .stButton > button, .stLinkButton > a {
            color: #fff !important;
            background: linear-gradient(#374043, #181d1f) !important;
            border: 3px solid #080b0c !important;
            border-radius: .5rem !important;
            box-shadow: 0 4px 0 #07090a !important;
            font: 800 .78rem/1.2 ui-monospace, "Courier New", monospace !important;
            letter-spacing: .03em;
            text-transform: uppercase;
          }
          .stButton > button:hover, .stLinkButton > a:hover {
            color: var(--ink) !important;
            background: var(--yellow) !important;
          }
          [data-baseweb="input"] > div,
          [data-baseweb="select"] > div,
          [data-testid="stNumberInput"] input {
            background: #fbf9e9;
            border-color: #41534b;
          }
          .dex-footer-panel {
            display: grid;
            grid-template-columns: 6rem 1fr auto;
            align-items: center;
            gap: 1.2rem;
            margin-top: 3rem;
            padding: 1.2rem 1.35rem;
            color: #fff4ed;
            background: linear-gradient(145deg, var(--dex-red-bright), var(--dex-red-dark));
            border: 4px solid var(--dex-red-deep);
            border-radius: 1rem;
            box-shadow: 0 8px 0 #5c0a13;
          }
          .dpad {
            position: relative;
            width: 4.5rem;
            height: 4.5rem;
          }
          .dpad::before, .dpad::after {
            content: "";
            position: absolute;
            background: linear-gradient(#3e484b, #15191b);
            border: 2px solid #080a0b;
            border-radius: .3rem;
            box-shadow: 0 3px 0 #090b0c;
          }
          .dpad::before { width: 1.65rem; height: 4.5rem; left: 1.42rem; }
          .dpad::after { width: 4.5rem; height: 1.65rem; top: 1.42rem; }
          .footer-copy strong {
            display: block;
            font: 900 1rem/1 ui-monospace, "Courier New", monospace;
            letter-spacing: .08em;
          }
          .footer-copy span {
            display: block;
            margin-top: .4rem;
            color: #ffdcd5;
            font-size: .76rem;
          }
          .footer-buttons { display: flex; gap: .7rem; }
          .footer-button {
            width: 2.8rem;
            height: 2.8rem;
            border: 3px solid #531017;
            border-radius: 50%;
            box-shadow: inset 0 -5px 0 rgba(0,0,0,.22), 0 3px 0 #531017;
          }
          .footer-button.yellow { background: var(--yellow); }
          .footer-button.blue { background: var(--blue); }
          hr { border-color: rgba(31, 63, 53, .32); }
          @media (max-width: 760px) {
            .block-container {
              margin-top: .45rem;
              padding: 1rem .85rem 2.5rem;
              border-width: 8px;
              border-radius: 1.15rem;
            }
            .hero { padding: .7rem; border-width: 3px; }
            .hero .dex-screen { padding: 1.25rem; border-width: 5px; }
            .dex-hardware { min-height: 2.7rem; }
            .hardware-id { display: none; }
            .insight-card { min-height: auto; }
            .compact-context { align-items: flex-start; flex-direction: column; }
            .compact-facts { justify-content: flex-start; }
            .snapshot-stats, .snapshot-columns { grid-template-columns: 1fr; }
            .snapshot-heading { flex-direction: column; }
            .coach-report-head { flex-direction: column; }
            .diagnostic-grid { grid-template-columns: 1fr; }
            .dex-footer-panel { grid-template-columns: 4.5rem 1fr; }
            .footer-buttons { display: none; }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def format_utc_timestamp(timestamp: int | None, date_only: bool = True) -> str:
    if not timestamp:
        return "Unknown"
    date = datetime.fromtimestamp(timestamp, tz=UTC)
    return date.strftime("%b %-d, %Y" if date_only else "%b %-d, %Y %H:%M UTC")


def render_hero(
    tier: TierConfig,
    min_rating: int,
    summary: dict,
) -> None:
    first_date = format_utc_timestamp(summary.get("first_upload"))
    last_date = format_utc_timestamp(summary.get("last_upload"))
    st.markdown(
        f"""
        <div class="hero dex-console">
          <div class="dex-hardware">
            <span class="hardware-light blue"></span>
            <span class="hardware-light red"></span>
            <span class="hardware-light yellow"></span>
            <span class="hardware-light green"></span>
            <span class="hardware-id">DATA UNIT // SHWD-09</span>
          </div>
          <div class="dex-screen">
            <div class="screen-status">
              <span>METAGAME SCAN TERMINAL</span>
              <span class="screen-online">● DATA ONLINE</span>
            </div>
            <div class="eyebrow">Senior project · competitive battle analytics</div>
            <h1>Pokémon Showdown<br>Meta Dex</h1>
            <p>
              A connected field guide to how people build teams and win battles in
              {escape(tier.label)}. Every reading links back to its evidence.
            </p>
            <div class="context-strip">
              <span class="context-chip">{summary['total_matches']:,} BATTLES</span>
              <span class="context-chip">RATING {min_rating:,}+</span>
              <span class="context-chip">{escape(first_date)} – {escape(last_date)}</span>
              <span class="context-chip">{escape(tier.plain_name).upper()}</span>
            </div>
          </div>
          <div class="console-controls">
            <span class="control-disc"></span>
            <span class="speaker-grille"></span>
            <span class="control-key yellow"></span>
            <span class="control-key green"></span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_compact_context(
    tier: TierConfig,
    min_rating: int,
    summary: dict,
    dataset: TierDataset,
) -> None:
    """Keep detail pages contextual without repeating the full landing hero."""
    st.markdown(
        f"""
        <div class="compact-context">
          <div>
            <div class="compact-kicker">SHOWDOWN META DEX · FOCUSED VIEW</div>
            <div class="compact-title">{escape(tier.label)} · {escape(tier.plain_name)}</div>
          </div>
          <div class="compact-facts">
            <span>{escape(tier.label)}</span>
            <span>rating {min_rating:,}+</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_source_badge(dataset)


def render_device_footer() -> None:
    st.markdown(
        """
        <div class="dex-footer-panel">
          <div class="dpad" aria-hidden="true"></div>
          <div class="footer-copy">
            <strong>SHOWDOWN META LAB // FIELD UNIT</strong>
            <span>Deterministic analysis · traceable evidence · public replay data</span>
          </div>
          <div class="footer-buttons" aria-hidden="true">
            <span class="footer-button yellow"></span>
            <span class="footer-button blue"></span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_intro(text: str) -> None:
    st.markdown(
        f'<p class="section-intro">{escape(text)}</p>',
        unsafe_allow_html=True,
    )


def render_plain_callout(text: str) -> None:
    st.markdown(
        f'<div class="plain-callout"><strong>In plain English:</strong> {escape(text)}</div>',
        unsafe_allow_html=True,
    )


def render_insight_card(
    label: str,
    title: str,
    copy: str,
    url: str,
    link_text: str = "Explore the evidence →",
) -> None:
    st.markdown(
        f"""
        <a class="insight-card" href="{escape(url, quote=True)}" target="_self">
          <div class="insight-label">{escape(label)}</div>
          <div class="insight-title">{escape(title)}</div>
          <div class="insight-copy">{escape(copy)}</div>
          <div class="insight-link">{escape(link_text)}</div>
        </a>
        """,
        unsafe_allow_html=True,
    )


def render_source_badge(dataset: TierDataset) -> None:
    if dataset.release_check_status == "cached-fallback":
        verification_label = "Previously verified cache"
        source_label = "live GitHub check temporarily unavailable"
    else:
        verification_label = "GitHub release verified"
        source_label = "validated temporary cache" if dataset.cache_hit else "fresh download"
    integrity_note = (
        "complete manifest match"
        if dataset.integrity_gap == 0
        else f"{abs(dataset.integrity_gap)}-battle manifest gap disclosed"
    )
    st.markdown(
        (
            f'<a class="source-badge" href="{escape(dataset.release_url, quote=True)}" '
            f'target="_blank">● {escape(verification_label)} · {escape(source_label)} · '
            f'{escape(integrity_note)} ↗</a>'
        ),
        unsafe_allow_html=True,
    )


def pokemon_table(
    stats: pl.DataFrame,
    tier: str,
    min_rating: int,
    key: str,
) -> None:
    display = stats.with_columns(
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
        pl.col("usage_rate_pct").alias("Usage"),
        (pl.col("win_rate") * 100).round(1).alias("Win rate"),
        (pl.col("win_rate_low") * 100).round(1).alias("95% low"),
        (pl.col("win_rate_high") * 100).round(1).alias("95% high"),
        pl.col("avg_rating").alias("Avg. rating"),
    ])
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        key=key,
        column_config={
            "Profile": st.column_config.LinkColumn(
                "Open",
                display_text="View →",
                help="Open the connected Pokémon profile.",
            ),
            "Usage": st.column_config.NumberColumn(format="%.1f%%"),
            "Win rate": st.column_config.NumberColumn(format="%.1f%%"),
            "95% low": st.column_config.NumberColumn(format="%.1f%%"),
            "95% high": st.column_config.NumberColumn(format="%.1f%%"),
            "Avg. rating": st.column_config.NumberColumn(format="%.0f"),
        },
    )


def matches_table(
    matches: pl.DataFrame,
    tier: str,
    min_rating: int,
    key: str,
) -> None:
    def linked_player_name(player: str) -> str:
        # The fragment gives LinkColumn a human-readable label to extract while
        # the encoded query parameter remains the actual navigation target.
        return f"{player_profile_url(tier, min_rating, player)}#player={player}"

    display = matches.with_columns([
        pl.col("match_id")
        .map_elements(
            lambda match_id: match_profile_url(tier, min_rating, match_id),
            return_dtype=pl.Utf8,
        )
        .alias("details"),
        pl.col("winner")
        .map_elements(
            linked_player_name,
            return_dtype=pl.Utf8,
        )
        .alias("winner_link"),
        pl.col("loser")
        .map_elements(
            linked_player_name,
            return_dtype=pl.Utf8,
        )
        .alias("loser_link"),
    ]).select([
        pl.col("details").alias("Battle"),
        pl.col("played_at").alias("Played"),
        pl.col("winner_link").alias("Winner"),
        pl.col("loser_link").alias("Loser"),
        pl.col("avg_rating").alias("Avg. rating"),
        pl.col("turns").alias("Turns"),
    ])
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        key=key,
        column_config={
            "Battle": st.column_config.LinkColumn("Battle", display_text="Open →"),
            "Winner": st.column_config.LinkColumn(
                "Winner",
                display_text=r".*#player=(.*)$",
                alignment="left",
            ),
            "Loser": st.column_config.LinkColumn(
                "Loser",
                display_text=r".*#player=(.*)$",
                alignment="left",
            ),
            "Avg. rating": st.column_config.NumberColumn(format="%.0f"),
        },
    )


def render_team_card(
    record: dict,
    role: str,
    tier: str,
    min_rating: int,
) -> None:
    player = record.get("player", "Unknown")
    player_url = player_profile_url(tier, min_rating, player)
    css_role = "winner" if role == "Winner" else "runner-up"
    strategy = classify_team_strategy(record.get("pokemon"), record.get("moves"))
    observed_moves = observed_moves_by_species(record.get("moves"))
    strategy_title = escape(" • ".join(strategy.evidence), quote=True)
    strategy_tags = " · ".join(strategy.tags) if strategy.tags else "No special structure tag"
    move_items = "".join(
        f"<li><strong>{escape(species)}:</strong> "
        f"{escape(', '.join(move_names))}</li>"
        for species, move_names in observed_moves.items()
    )
    move_block = (
        f'<div class="observed-moves"><strong>Moves observed in this replay</strong>'
        f"<ul>{move_items}</ul></div>"
        if move_items
        else ""
    )
    pokemon_link_items = []
    for pokemon in record.get("pokemon", []):
        profile_url = pokemon_profile_url(tier, min_rating, pokemon)
        pokemon_link_items.append(
            f'<li><a href="{escape(profile_url, quote=True)}" '
            f'target="_self">{escape(pokemon)}</a></li>'
        )
    pokemon_links = "".join(pokemon_link_items)
    st.markdown(
        f"""
        <div class="team-card {css_role}">
          <div class="insight-label">{escape(role)}</div>
          <div class="insight-title">
            <a href="{escape(player_url, quote=True)}" target="_self">{escape(player)}</a>
          </div>
          <div class="insight-copy">Rating: {record.get('rating') or 'not recorded'}</div>
          <div class="strategy-line" title="{strategy_title}">
            <span class="strategy-pill">{escape(strategy.label)}</span>
            <span class="strategy-basis">
              {escape(strategy.technical_name)} · {escape(strategy.basis)}
            </span>
          </div>
          <div class="strategy-tags">{escape(strategy_tags)}</div>
          <ul>{pokemon_links}</ul>
          {move_block}
        </div>
        """,
        unsafe_allow_html=True,
    )

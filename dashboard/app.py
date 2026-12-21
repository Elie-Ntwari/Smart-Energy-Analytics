"""
Smart Energy Analytics — Electricity Load Monitoring
Lecture exclusive BigQuery GOLD (fact_electricity_load).
"""

from __future__ import annotations

import os
from datetime import date, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from lib.bq import (
    BigQueryUnavailableError,
    fetch_timeseries,
    fetch_zone_ranking,
    list_countries,
    list_zones,
    probe_gold,
)

st.set_page_config(
    page_title="SEA — Electricity Load",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Identité visuelle
# ---------------------------------------------------------------------------

TEAL = "#19D3C5"
AMBER = "#F5A524"
VIOLET = "#7C5CFF"
INK = "#E6EDF5"
MUTED = "#8FA3B8"
GRID = "rgba(255,255,255,0.06)"
DAYS = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stMarkdown, .stText { font-family: 'Inter', sans-serif; }
#MainMenu, footer, header [data-testid="stToolbar"] { visibility: hidden; }

.stApp {
  background:
    radial-gradient(1200px 600px at 10% -10%, rgba(25,211,197,0.10), transparent 60%),
    radial-gradient(900px 500px at 100% 0%, rgba(124,92,255,0.12), transparent 55%),
    #070F1A;
}
.block-container { padding-top: 1.4rem; padding-bottom: 2rem; max-width: 1400px; }

section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0B1626 0%, #08111D 100%);
  border-right: 1px solid rgba(255,255,255,0.06);
}
section[data-testid="stSidebar"] label { color: #8FA3B8 !important; font-size: .78rem;
  text-transform: uppercase; letter-spacing: .06em; font-weight: 600; }

.sea-brand { display:flex; align-items:center; gap:.7rem; margin: .2rem 0 1.2rem 0; }
.sea-logo { width:38px; height:38px; border-radius:12px; display:grid; place-items:center;
  background: linear-gradient(135deg, #19D3C5, #7C5CFF); font-size:1.2rem;
  box-shadow: 0 6px 20px rgba(25,211,197,.35); }
.sea-brand b { color:#E6EDF5; font-size:1rem; letter-spacing:.01em; }
.sea-brand span { display:block; color:#8FA3B8; font-size:.72rem; }

.sea-top { display:flex; justify-content:space-between; align-items:flex-end; gap:1rem;
  margin-bottom: 1.1rem; flex-wrap: wrap; }
.sea-top h1 { margin:0; font-size:1.9rem; font-weight:800; color:#E6EDF5; letter-spacing:-.02em; }
.sea-top p { margin:.25rem 0 0 0; color:#8FA3B8; font-size:.92rem; }
.sea-pills { display:flex; gap:.5rem; flex-wrap:wrap; }
.sea-pill { padding:.38rem .75rem; border-radius:999px; font-size:.76rem; font-weight:600;
  border:1px solid rgba(255,255,255,0.08); background: rgba(255,255,255,0.03); color:#C9D6E3; }
.sea-pill.ok { color:#19D3C5; border-color: rgba(25,211,197,.35); background: rgba(25,211,197,.08); }

.sea-kpis { display:grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap:1rem; margin-bottom:1rem; }
@media (max-width: 1100px) { .sea-kpis { grid-template-columns: repeat(2, minmax(0,1fr)); } }
.sea-kpi { position:relative; overflow:hidden; padding:1.05rem 1.15rem; border-radius:18px;
  background: linear-gradient(160deg, rgba(255,255,255,0.055), rgba(255,255,255,0.015));
  border:1px solid rgba(255,255,255,0.07); }
.sea-kpi::before { content:""; position:absolute; inset:0 auto 0 0; width:3px; background: var(--accent); }
.sea-kpi .lbl { color:#8FA3B8; font-size:.74rem; text-transform:uppercase; letter-spacing:.07em; font-weight:600; }
.sea-kpi .val { color:#E6EDF5; font-size:1.75rem; font-weight:800; margin-top:.35rem; letter-spacing:-.02em; }
.sea-kpi .val small { font-size:.85rem; color:#8FA3B8; font-weight:600; margin-left:.25rem; }
.sea-kpi .sub { color: var(--accent); font-size:.78rem; margin-top:.2rem; font-weight:600; }

.sea-card-title { color:#E6EDF5; font-weight:700; font-size:1rem; margin:0; }
.sea-card-sub { color:#8FA3B8; font-size:.8rem; margin:.15rem 0 .4rem 0; }
div[data-testid="stVerticalBlockBorderWrapper"] {
  background: linear-gradient(160deg, rgba(255,255,255,0.04), rgba(255,255,255,0.01));
  border:1px solid rgba(255,255,255,0.07) !important; border-radius:18px !important;
}

.sea-empty { padding: 2.5rem 1.5rem; text-align: center; border: 1px dashed rgba(143,163,184,0.35);
  border-radius: 18px; background: rgba(255,255,255,0.02); color:#C9D6E3; }
.sea-empty h2 { color:#E6EDF5; }
.sea-foot { color:#5F748A; font-size:.75rem; text-align:center; margin-top:1.2rem; }
</style>
""",
    unsafe_allow_html=True,
)


def style_fig(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height,
        margin={"l": 8, "r": 8, "t": 8, "b": 8},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif", "color": MUTED, "size": 12},
        hoverlabel={"bgcolor": "#0F1D2E", "bordercolor": "#1E3248", "font_color": INK},
        showlegend=False,
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=GRID)
    return fig


def card_header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<p class="sea-card-title">{title}</p><p class="sea-card-sub">{subtitle}</p>',
        unsafe_allow_html=True,
    )


def fmt_mw(value: float) -> str:
    return f"{value:,.0f}".replace(",", " ")


# ---------------------------------------------------------------------------
# Blocs de page
# ---------------------------------------------------------------------------


def render_brand() -> None:
    st.markdown(
        """
        <div class="sea-brand">
          <div class="sea-logo">⚡</div>
          <div><b>Smart Energy Analytics</b><span>Groupe 4 · UPC-FASI · 2026</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_top(zone: str | None, period: str, rows: int | None) -> None:
    pills = '<span class="sea-pill ok">● BigQuery Gold connecté</span>' if rows else ""
    if rows:
        pills += f'<span class="sea-pill">{fmt_mw(rows)} lignes</span>'
    if zone:
        pills += f'<span class="sea-pill">Zone {zone}</span>'
    pills += f'<span class="sea-pill">{period}</span>'
    st.markdown(
        f"""
        <div class="sea-top">
          <div>
            <h1>Electricity Load Monitoring</h1>
            <p>Charge électrique réelle ENTSO-E · profils, pointes et comparaison des zones · unité MW (puissance)</p>
          </div>
          <div class="sea-pills">{pills}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty(reason: str, detail: str = "") -> None:
    st.markdown(
        f"""
        <div class="sea-empty">
          <h2>Aucune donnée disponible</h2>
          <p>Exécutez le pipeline d'ingestion pour alimenter le dashboard.</p>
          <p>Statut : <code>{reason}</code></p>
          <p>{detail}</p>
          <p style="margin-top:1rem;text-align:left;max-width:36rem;margin-left:auto;margin-right:auto">
            1. <code>make launch</code> ou <code>scripts/launch.ps1</code> / <code>launch.sh</code><br/>
            2. Kestra → importer les flows namespace <code>sea</code><br/>
            3. Flow <code>06_pipeline_full</code> avec <code>ingest_mode=sample_5</code> ou <code>all</code><br/>
            4. Recharger cette page
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpis(ts: pd.DataFrame) -> None:
    load = ts["load_mw"]
    peak_idx = load.idxmax()
    low_idx = load.idxmin()
    peak_ts = pd.to_datetime(ts.loc[peak_idx, "timestamp_utc"])
    low_ts = pd.to_datetime(ts.loc[low_idx, "timestamp_utc"])
    load_factor = load.mean() / load.max() * 100 if load.max() else 0
    cards = [
        ("Charge moyenne", fmt_mw(load.mean()), "MW", f"{len(ts):,} points".replace(",", " "), TEAL),
        ("Pointe", fmt_mw(load.max()), "MW", peak_ts.strftime("le %d/%m/%Y à %Hh UTC"), AMBER),
        ("Creux", fmt_mw(load.min()), "MW", low_ts.strftime("le %d/%m/%Y à %Hh UTC"), VIOLET),
        ("Facteur de charge", f"{load_factor:.0f}", "%", "moyenne ÷ pointe", TEAL),
    ]
    html = "".join(
        f'<div class="sea-kpi" style="--accent:{accent}"><div class="lbl">{label}</div>'
        f'<div class="val">{value}<small>{unit}</small></div><div class="sub">{sub}</div></div>'
        for label, value, unit, sub, accent in cards
    )
    st.markdown(f'<div class="sea-kpis">{html}</div>', unsafe_allow_html=True)


def chart_timeseries(ts: pd.DataFrame) -> go.Figure:
    peak = ts.loc[ts["load_mw"].idxmax()]
    t = pd.to_datetime(ts["timestamp_utc"])
    fig = go.Figure()
    if (t.max() - t.min()).days > 60:
        daily = ts.assign(day=t.dt.floor("D")).groupby("day")["load_mw"].agg(["mean", "min", "max"])
        fig.add_trace(go.Scatter(x=daily.index, y=daily["max"], mode="lines",
                                 line={"width": 0}, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=daily.index, y=daily["min"], mode="lines", line={"width": 0},
                                 fill="tonexty", fillcolor="rgba(25,211,197,0.13)", hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=daily.index, y=daily["mean"], mode="lines", line={"color": TEAL, "width": 2.2},
            customdata=daily[["min", "max"]].values,
            hovertemplate=("%{x|%d/%m/%Y}<br><b>Moyenne %{y:,.0f} MW</b>"
                           "<br>Min %{customdata[0]:,.0f} · Max %{customdata[1]:,.0f}<extra></extra>"),
        ))
    else:
        fig.add_trace(go.Scatter(
            x=ts["timestamp_utc"], y=ts["load_mw"], mode="lines",
            line={"color": TEAL, "width": 1.8}, fill="tozeroy", fillcolor="rgba(25,211,197,0.12)",
            hovertemplate="%{x|%d/%m/%Y %Hh}<br><b>%{y:,.0f} MW</b><extra></extra>",
        ))
    fig.add_trace(go.Scatter(
        x=[peak["timestamp_utc"]], y=[peak["load_mw"]], mode="markers",
        marker={"color": AMBER, "size": 11, "line": {"color": "#070F1A", "width": 2}},
        hovertemplate="Pointe<br><b>%{y:,.0f} MW</b><extra></extra>",
    ))
    fig.update_yaxes(range=[ts["load_mw"].min() * 0.9, ts["load_mw"].max() * 1.05], ticksuffix=" MW")
    return style_fig(fig, 360)


def chart_hourly(ts: pd.DataFrame) -> go.Figure:
    hourly = ts.assign(hour=pd.to_datetime(ts["timestamp_utc"]).dt.hour)
    hourly = hourly.groupby("hour", as_index=False)["load_mw"].mean()
    peak_hour = int(hourly.loc[hourly["load_mw"].idxmax(), "hour"])
    colors = [AMBER if h == peak_hour else "rgba(25,211,197,0.55)" for h in hourly["hour"]]
    fig = go.Figure(
        go.Bar(
            x=hourly["hour"],
            y=hourly["load_mw"],
            marker={"color": colors, "line": {"width": 0}},
            hovertemplate="%{x}h UTC<br><b>%{y:,.0f} MW</b><extra></extra>",
        )
    )
    fig.update_xaxes(dtick=3, ticksuffix="h")
    fig.update_yaxes(range=[hourly["load_mw"].min() * 0.9, hourly["load_mw"].max() * 1.03])
    return style_fig(fig, 300)


def chart_heatmap(ts: pd.DataFrame) -> go.Figure:
    t = pd.to_datetime(ts["timestamp_utc"])
    grid = (
        ts.assign(day=t.dt.dayofweek, hour=t.dt.hour)
        .pivot_table(index="day", columns="hour", values="load_mw", aggfunc="mean")
        .reindex(index=range(7), columns=range(24))
    )
    fig = go.Figure(
        go.Heatmap(
            z=grid.values,
            x=[f"{h}h" for h in grid.columns],
            y=DAYS,
            colorscale=[[0, "#0B1A2B"], [0.45, "#1C5E7A"], [0.75, TEAL], [1, AMBER]],
            hovertemplate="%{y} %{x}<br><b>%{z:,.0f} MW</b><extra></extra>",
            showscale=False,
            xgap=2,
            ygap=2,
        )
    )
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(tickangle=0, tickmode="array", tickvals=[f"{h}h" for h in range(0, 24, 3)])
    return style_fig(fig, 300)


def chart_ranking(rank: pd.DataFrame, zone: str) -> go.Figure:
    data = rank.sort_values("avg_mw")
    colors = [AMBER if z == zone else "rgba(124,92,255,0.65)" for z in data["zone_key"]]
    fig = go.Figure(
        go.Bar(
            x=data["avg_mw"],
            y=data["zone_key"],
            orientation="h",
            marker={"color": colors, "line": {"width": 0}},
            customdata=data[["country_code", "max_mw", "n"]].values,
            hovertemplate=(
                "<b>%{y}</b> (%{customdata[0]})<br>Moyenne %{x:,.0f} MW"
                "<br>Pointe %{customdata[1]:,.0f} MW<br>%{customdata[2]:,} points<extra></extra>"
            ),
        )
    )
    fig.update_xaxes(ticksuffix=" MW")
    return style_fig(fig, max(320, 26 * len(data) + 40))


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------


def main() -> None:
    with st.sidebar:
        render_brand()

    status = probe_gold()
    if not status.get("ok"):
        render_top(None, "—", None)
        if status.get("reason") == "unavailable":
            st.error("BigQuery inaccessible. Vérifiez credentials et projet GCP.")
            st.code(status.get("error", ""), language="text")
        else:
            render_empty(status.get("reason", "unknown"), status.get("error", ""))
        return

    with st.sidebar:
        st.caption("Filtres · lecture Gold uniquement")
        start = st.date_input("Début", value=date(2024, 1, 1))
        end = st.date_input("Fin", value=date(2024, 12, 31))
        if start >= end:
            st.error("La date de début doit précéder la fin.")
            return
        try:
            countries = list_countries()
        except BigQueryUnavailableError as exc:
            st.error(str(exc))
            return
        if not countries:
            render_empty("empty", "Aucune zone/pays en Gold.")
            return
        country = st.selectbox("Pays", ["(tous)"] + countries)
        zones = list_zones(None if country == "(tous)" else country)
        if not zones:
            st.warning("Aucune zone pour ce filtre.")
            return
        preferred = next((z for z in ("FR", "DE_LU", "ES") if z in zones), zones[0])
        zone = st.selectbox("Zone électrique", zones, index=zones.index(preferred))
        resolution = st.selectbox("Résolution", ["(toutes)", "PT15M", "PT30M", "PT60M"])
        st.divider()
        st.caption(
            "Grain : zone × horodatage. Ne pas additionner des zones sans vérifier leurs périmètres."
        )

    start_s = start.isoformat()
    end_s = (end + timedelta(days=1)).isoformat()
    res = None if resolution == "(toutes)" else resolution
    period = f"{start:%d/%m/%Y} → {end:%d/%m/%Y}"

    render_top(zone, period, status.get("rows"))

    ts = fetch_timeseries(zone, start_s, end_s, res)
    if ts.empty:
        st.info("Aucune série pour ce filtre. Élargissez la période ou changez de zone.")
    else:
        render_kpis(ts)

        with st.container(border=True):
            card_header("Évolution de la charge", f"Zone {zone} · moyenne journalière et plage min–max au-delà de deux mois · point orange = pointe")
            st.plotly_chart(chart_timeseries(ts), width="stretch")

        left, right = st.columns(2)
        with left, st.container(border=True):
            card_header("Profil horaire moyen", "Charge moyenne par heure (UTC) · heure de pointe en orange")
            st.plotly_chart(chart_hourly(ts), width="stretch")
        with right, st.container(border=True):
            card_header("Carte de chaleur jour × heure", "Quand la demande est-elle la plus forte dans la semaine ?")
            st.plotly_chart(chart_heatmap(ts), width="stretch")

    rank = fetch_zone_ranking(start_s, end_s, limit=20)
    with st.container(border=True):
        card_header(
            "Classement des zones",
            "Charge moyenne sur la période · zone sélectionnée en orange · comparaison, pas addition",
        )
        if rank.empty:
            st.info("Pas de données comparatives.")
        else:
            st.plotly_chart(chart_ranking(rank, zone), width="stretch")

    st.markdown(
        f'<div class="sea-foot">UPC-FASI 2026 · Groupe 4 · ENTSO-E Actual Load · '
        f"Projet {os.getenv('GCP_PROJECT_ID', 'n/d')} · Dataset "
        f"{os.getenv('STREAMLIT_BQ_DATASET', os.getenv('BQ_GOLD_DATASET', 'sea_gold'))}</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()

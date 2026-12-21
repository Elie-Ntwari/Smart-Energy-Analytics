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
# Identité visuelle : fond clair chaud, cartes blanches, noir + jaune
# ---------------------------------------------------------------------------

INK = "#1C1C1C"
YELLOW = "#F2B705"
MUTED = "#8A8680"
GRID = "rgba(0,0,0,0.06)"
DAYS = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
DAY_LETTERS = ["L", "M", "M", "J", "V", "S", "D"]

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown { font-family: 'Inter', sans-serif; }
#MainMenu, footer, header [data-testid="stToolbar"] { visibility: hidden; }

.stApp {
  background:
    radial-gradient(900px 520px at 100% -5%, rgba(242,183,5,0.22), transparent 60%),
    linear-gradient(180deg, #EFEDE8 0%, #E9E7E2 100%);
}
.block-container { padding-top: 2.2rem; padding-bottom: 2rem; max-width: 1440px; }

section[data-testid="stSidebar"] { background: #F7F6F3; border-right: 1px solid rgba(0,0,0,0.06); }
section[data-testid="stSidebar"] label { color: #6F6B65 !important; font-size: .76rem;
  text-transform: uppercase; letter-spacing: .06em; font-weight: 600; }

.sea-brand { display:inline-flex; align-items:center; gap:.55rem; padding:.45rem .95rem .45rem .5rem;
  border:1px solid rgba(0,0,0,.12); border-radius:999px; background:#fff; margin:.2rem 0 1.2rem 0; }
.sea-dot { width:30px; height:30px; border-radius:50%; display:grid; place-items:center;
  background:#1C1C1C; color:#F2B705; font-size:.95rem; }
.sea-brand b { color:#1C1C1C; font-size:.92rem; }

.sea-nav { display:flex; justify-content:flex-end; gap:.5rem; flex-wrap:wrap; margin-bottom:.6rem; }
.sea-nav .group { display:flex; gap:.25rem; padding:.3rem; background:#fff; border-radius:999px; }
.sea-chip { padding:.42rem .9rem; border-radius:999px; font-size:.8rem; color:#3A3835; font-weight:500; }
.sea-chip.on { background:#1C1C1C; color:#fff; }
.sea-chip.live { display:flex; align-items:center; gap:.4rem; }
.sea-chip.live i { width:9px; height:9px; border-radius:50%; background:#1FA855; display:inline-block; }

.sea-hero { display:flex; justify-content:space-between; align-items:flex-end; gap:2rem; flex-wrap:wrap;
  margin: .4rem 0 1.4rem 0; }
.sea-hero h1 { font-size:2.7rem; font-weight:400; color:#1C1C1C; letter-spacing:-.03em; margin:0 0 1rem 0; }
.sea-split { display:flex; gap:.5rem; align-items:flex-end; }
.sea-split .seg { display:flex; flex-direction:column; gap:.35rem; }
.sea-split .seg span { font-size:.78rem; color:#3A3835; }
.sea-split .bar { height:34px; border-radius:999px; display:flex; align-items:center; padding:0 .8rem;
  font-size:.75rem; font-weight:600; }
.bar.dark { background:#1C1C1C; color:#fff; }
.bar.yel { background:#F2B705; color:#1C1C1C; }
.bar.hatch { color:#3A3835; background: repeating-linear-gradient(135deg,#DDDAD3 0 6px,#ECEAE5 6px 12px); }
.sea-stats { display:flex; gap:1.6rem; align-items:flex-end; }
.sea-stat { display:flex; align-items:flex-end; gap:.6rem; }
.sea-stat .ic { width:30px; height:30px; border-radius:9px; background:#fff; display:grid; place-items:center;
  font-size:.8rem; margin-bottom:.55rem; }
.sea-stat .lb { font-size:.78rem; color:#3A3835; margin-bottom:.55rem; line-height:1.1; }
.sea-stat .nb { font-size:2.9rem; font-weight:300; color:#1C1C1C; letter-spacing:-.04em; line-height:1; }

div[class*="st-key-card"] {
  background:#FFFFFF; border:none !important; border-radius:28px !important;
  box-shadow: 0 1px 2px rgba(0,0,0,.04);
}
header[data-testid="stHeader"] { background: transparent; height: 0; }
.sea-ct { display:flex; justify-content:space-between; align-items:center; }
.sea-ct p { margin:0; font-size:1.2rem; font-weight:500; color:#1C1C1C; }
.sea-ct i { width:34px; height:34px; border-radius:50%; background:#fff; display:grid; place-items:center;
  font-style:normal; font-size:.9rem; box-shadow:0 1px 3px rgba(0,0,0,.08); }
.sea-cs { color:#8A8680; font-size:.8rem; margin:.15rem 0 .2rem 0; }
.sea-big { font-size:2.4rem; font-weight:300; letter-spacing:-.03em; color:#1C1C1C; margin:.4rem 0 0 0; }
.sea-big small { font-size:.8rem; color:#8A8680; margin-left:.5rem; letter-spacing:0; }

.sea-dark { background:#2A2A2A; border-radius:28px; padding:1.3rem 1.4rem; color:#fff; }
.sea-dark .hd { display:flex; justify-content:space-between; align-items:baseline; margin-bottom:.4rem; }
.sea-dark .hd p { margin:0; font-size:1.2rem; font-weight:500; color:#fff; }
.sea-dark .hd b { font-size:2.2rem; font-weight:300; }
.sea-row { display:flex; align-items:center; gap:.8rem; padding:.7rem 0; border-bottom:1px solid rgba(255,255,255,.07); }
.sea-row .ic { width:30px; height:30px; border-radius:50%; background:#3A3A3A; display:grid; place-items:center;
  font-size:.75rem; color:#bbb; }
.sea-row .tx { flex:1; font-size:.9rem; color:#E8E6E2; }
.sea-row .tx small { display:block; color:#8E8A84; font-size:.72rem; }
.sea-row .ck { width:20px; height:20px; border-radius:50%; background:#F2B705; color:#1C1C1C; display:grid;
  place-items:center; font-size:.65rem; font-weight:700; }

.sea-meter { display:flex; gap:.35rem; margin-top:.5rem; }
.sea-meter div { height:34px; border-radius:12px; display:flex; align-items:center; padding:0 .7rem;
  font-size:.78rem; font-weight:600; }
.sea-meter-l { display:flex; justify-content:space-between; font-size:.72rem; color:#3A3835; margin-top:.6rem; }

.sea-empty { padding:2.5rem 1.5rem; text-align:center; border:1px dashed rgba(0,0,0,.2);
  border-radius:28px; background:#FAF9F7; color:#3A3835; }
.sea-foot { color:#8A8680; font-size:.75rem; text-align:center; margin-top:1.2rem; }
</style>
""",
    unsafe_allow_html=True,
)


def style_fig(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height,
        margin={"l": 4, "r": 4, "t": 6, "b": 4},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif", "color": MUTED, "size": 12},
        hoverlabel={"bgcolor": INK, "bordercolor": INK, "font_color": "#fff"},
        showlegend=False,
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, showline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, showline=False)
    return fig


def nb(value: float) -> str:
    return f"{value:,.0f}".replace(",", " ")


def card_title(title: str, subtitle: str = "") -> None:
    sub = f'<p class="sea-cs">{subtitle}</p>' if subtitle else ""
    st.markdown(f'<div class="sea-ct"><p>{title}</p><i>↗</i></div>{sub}', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Blocs
# ---------------------------------------------------------------------------


def render_brand() -> None:
    st.markdown(
        '<div class="sea-brand"><div class="sea-dot">⚡</div><b>Smart Energy</b></div>',
        unsafe_allow_html=True,
    )


def render_nav(zone: str | None, period: str, connected: bool) -> None:
    live = '<span class="sea-chip live"><i></i>Gold connecté</span>' if connected else ""
    zone_chip = f'<span class="sea-chip on">Zone {zone}</span>' if zone else ""
    st.markdown(
        f'<div class="sea-nav"><div class="group">{zone_chip}'
        f'<span class="sea-chip">{period}</span><span class="sea-chip">ENTSO-E Actual Load</span></div>'
        f'<div class="group">{live}</div></div>',
        unsafe_allow_html=True,
    )


def load_bands(ts: pd.DataFrame) -> tuple[float, float, float]:
    load = ts["load_mw"]
    peak = load.max()
    high = (load >= 0.85 * peak).mean() * 100
    low = (load < 0.55 * peak).mean() * 100
    return high, 100 - high - low, low


def render_hero(zone: str, ts: pd.DataFrame, rows: int) -> None:
    high, mid, low = load_bands(ts)
    load = ts["load_mw"]
    st.markdown(
        f"""
        <div class="sea-hero">
          <div>
            <h1>Charge électrique, zone {zone}</h1>
            <div class="sea-split">
              <div class="seg"><span>Régime normal</span>
                <div class="bar dark" style="width:{max(mid, 8) * 2.6:.0f}px">{mid:.0f}%</div></div>
              <div class="seg"><span>Pointe (≥ 85 %)</span>
                <div class="bar yel" style="width:{max(high, 6) * 2.6 + 40:.0f}px">{high:.0f}%</div></div>
              <div class="seg"><span>Creux (&lt; 55 %)</span>
                <div class="bar hatch" style="width:{max(low, 6) * 2.6 + 60:.0f}px">{low:.0f}%</div></div>
            </div>
          </div>
          <div class="sea-stats">
            <div class="sea-stat"><div class="ic">⌀</div><div class="lb">MW<br>moyen</div>
              <div class="nb">{nb(load.mean())}</div></div>
            <div class="sea-stat"><div class="ic">▲</div><div class="lb">MW<br>pointe</div>
              <div class="nb">{nb(load.max())}</div></div>
            <div class="sea-stat"><div class="ic">≡</div><div class="lb">Lignes<br>Gold</div>
              <div class="nb">{rows / 1e6:.1f}M</div></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_peak_days(ts: pd.DataFrame) -> None:
    t = pd.to_datetime(ts["timestamp_utc"])
    daily = ts.assign(day=t.dt.floor("D"), ts=t).sort_values("load_mw", ascending=False)
    top = daily.drop_duplicates("day").head(6)
    rows = "".join(
        f'<div class="sea-row"><div class="ic">{i + 1}</div>'
        f'<div class="tx">{nb(r.load_mw)} MW<small>{DAYS[r.ts.dayofweek]} {r.ts:%d/%m/%Y · %Hh} UTC</small></div>'
        f'<div class="ck">✓</div></div>'
        for i, r in enumerate(top.itertuples())
    )
    st.markdown(
        f'<div class="sea-dark"><div class="hd"><p>Jours de pointe</p><b>{len(top)}/6</b></div>{rows}</div>',
        unsafe_allow_html=True,
    )


def chart_week_lollipop(ts: pd.DataFrame) -> tuple[go.Figure, float]:
    t = pd.to_datetime(ts["timestamp_utc"])
    week = ts.assign(d=t.dt.dayofweek).groupby("d")["load_mw"].mean().reindex(range(7))
    top_day = int(week.idxmax())
    base = week.min() * 0.92
    fig = go.Figure()
    for d, v in week.items():
        color = YELLOW if d == top_day else INK
        fig.add_trace(go.Scatter(x=[d, d], y=[base, v], mode="lines",
                                 line={"color": color, "width": 9}, hoverinfo="skip"))
    fig.add_trace(go.Scatter(
        x=list(week.index), y=[base] * 7, mode="markers",
        marker={"color": [YELLOW if d == top_day else INK for d in week.index], "size": 9},
        hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=list(week.index), y=list(week.values), mode="markers",
        marker={"color": "rgba(0,0,0,0)", "size": 18},
        customdata=DAYS, hovertemplate="%{customdata}<br><b>%{y:,.0f} MW</b><extra></extra>",
    ))
    fig.add_annotation(x=top_day, y=week[top_day], text=f"{DAYS[top_day]} · max", showarrow=False,
                       yshift=16, font={"color": INK, "size": 11}, bgcolor=YELLOW, borderpad=4)
    fig.update_xaxes(tickvals=list(range(7)), ticktext=DAY_LETTERS, showgrid=False)
    fig.update_yaxes(visible=False, range=[base * 0.98, week.max() * 1.08])
    return style_fig(fig, 250), float(week.mean())


def chart_peak_ring(ts: pd.DataFrame) -> go.Figure:
    t = pd.to_datetime(ts["timestamp_utc"])
    hourly = ts.assign(h=t.dt.hour).groupby("h")["load_mw"].mean()
    peak_hour = int(hourly.idxmax())
    factor = ts["load_mw"].mean() / ts["load_mw"].max()
    fig = go.Figure(go.Pie(
        values=[factor, 1 - factor], hole=0.78, sort=False, direction="clockwise",
        marker={"colors": [YELLOW, "#E4E1DA"], "line": {"width": 0}},
        textinfo="none", hoverinfo="skip",
    ))
    fig.add_annotation(text=f"{peak_hour:02d}:00", showarrow=False, y=0.58,
                       font={"color": INK, "size": 30})
    fig.add_annotation(text="heure de pointe (UTC)", showarrow=False, y=0.42,
                       font={"color": MUTED, "size": 11})
    fig.add_annotation(text=f"facteur de charge {factor * 100:.0f} %", showarrow=False, y=0.32,
                       font={"color": INK, "size": 11})
    return style_fig(fig, 220)


def render_seasons(ts: pd.DataFrame) -> None:
    t = pd.to_datetime(ts["timestamp_utc"])
    winter = ts[t.dt.month.isin([12, 1, 2])]["load_mw"].mean()
    summer = ts[t.dt.month.isin([6, 7, 8])]["load_mw"].mean()
    if pd.isna(winter) or pd.isna(summer) or not summer:
        st.markdown('<p class="sea-cs">Période trop courte pour comparer hiver et été.</p>',
                    unsafe_allow_html=True)
        return
    w_pct = winter / (winter + summer) * 100
    st.markdown(
        f"""
        <div class="sea-meter-l"><span>Hiver {nb(winter)} MW</span><span>Été {nb(summer)} MW</span></div>
        <div class="sea-meter">
          <div style="width:{w_pct:.0f}%;background:#F2B705;color:#1C1C1C">Déc–fév</div>
          <div style="width:{100 - w_pct:.0f}%;background:#1C1C1C;color:#fff">Juin–août</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def chart_timeseries(ts: pd.DataFrame) -> go.Figure:
    peak = ts.loc[ts["load_mw"].idxmax()]
    t = pd.to_datetime(ts["timestamp_utc"])
    fig = go.Figure()
    if (t.max() - t.min()).days > 60:
        daily = ts.assign(day=t.dt.floor("D")).groupby("day")["load_mw"].agg(["mean", "min", "max"])
        fig.add_trace(go.Scatter(x=daily.index, y=daily["max"], mode="lines",
                                 line={"width": 0}, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=daily.index, y=daily["min"], mode="lines", line={"width": 0},
                                 fill="tonexty", fillcolor="rgba(242,183,5,0.25)", hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=daily.index, y=daily["mean"], mode="lines", line={"color": INK, "width": 2},
            customdata=daily[["min", "max"]].values,
            hovertemplate=("%{x|%d/%m/%Y}<br><b>Moyenne %{y:,.0f} MW</b>"
                           "<br>Min %{customdata[0]:,.0f} · Max %{customdata[1]:,.0f}<extra></extra>"),
        ))
    else:
        fig.add_trace(go.Scatter(
            x=ts["timestamp_utc"], y=ts["load_mw"], mode="lines", line={"color": INK, "width": 1.6},
            hovertemplate="%{x|%d/%m/%Y %Hh}<br><b>%{y:,.0f} MW</b><extra></extra>",
        ))
    fig.add_trace(go.Scatter(
        x=[peak["timestamp_utc"]], y=[peak["load_mw"]], mode="markers",
        marker={"color": YELLOW, "size": 13, "line": {"color": INK, "width": 2}},
        hovertemplate="Pointe<br><b>%{y:,.0f} MW</b><extra></extra>",
    ))
    fig.update_yaxes(range=[ts["load_mw"].min() * 0.9, ts["load_mw"].max() * 1.05], ticksuffix=" MW")
    return style_fig(fig, 330)


def chart_heatmap(ts: pd.DataFrame) -> go.Figure:
    t = pd.to_datetime(ts["timestamp_utc"])
    grid = (
        ts.assign(day=t.dt.dayofweek, hour=t.dt.hour)
        .pivot_table(index="day", columns="hour", values="load_mw", aggfunc="mean")
        .reindex(index=range(7), columns=range(24))
    )
    fig = go.Figure(go.Heatmap(
        z=grid.values, x=[f"{h}h" for h in grid.columns], y=DAYS,
        colorscale=[[0, "#F1EFEA"], [0.5, "#C9C4B8"], [0.8, "#3A3835"], [1, YELLOW]],
        hovertemplate="%{y} %{x}<br><b>%{z:,.0f} MW</b><extra></extra>",
        showscale=False, xgap=3, ygap=3,
    ))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(tickangle=0, tickmode="array", tickvals=[f"{h}h" for h in range(0, 24, 3)],
                     showgrid=False)
    return style_fig(fig, 300)


def chart_ranking(rank: pd.DataFrame, zone: str) -> go.Figure:
    data = rank.sort_values("avg_mw")
    colors = [YELLOW if z == zone else INK for z in data["zone_key"]]
    fig = go.Figure(go.Bar(
        x=data["avg_mw"], y=data["zone_key"], orientation="h",
        marker={"color": colors, "line": {"width": 0}},
        customdata=data[["country_code", "max_mw", "n"]].values,
        hovertemplate=("<b>%{y}</b> (%{customdata[0]})<br>Moyenne %{x:,.0f} MW"
                       "<br>Pointe %{customdata[1]:,.0f} MW<br>%{customdata[2]:,} points<extra></extra>"),
    ))
    fig.update_xaxes(ticksuffix=" MW")
    fig.update_yaxes(showgrid=False)
    return style_fig(fig, 300)


def render_empty(reason: str, detail: str = "") -> None:
    st.markdown(
        f"""
        <div class="sea-empty">
          <h2>Aucune donnée disponible</h2>
          <p>Exécutez le pipeline d'ingestion pour alimenter le dashboard.</p>
          <p>Statut : <code>{reason}</code></p><p>{detail}</p>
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


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------


def main() -> None:
    with st.sidebar:
        render_brand()

    status = probe_gold()
    if not status.get("ok"):
        render_nav(None, "—", False)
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
        st.caption("Grain : zone × horodatage. Ne pas additionner des zones sans vérifier leurs périmètres.")

    start_s = start.isoformat()
    end_s = (end + timedelta(days=1)).isoformat()
    res = None if resolution == "(toutes)" else resolution
    render_nav(zone, f"{start:%d/%m/%Y} → {end:%d/%m/%Y}", True)

    ts = fetch_timeseries(zone, start_s, end_s, res)
    if ts.empty:
        st.info("Aucune série pour ce filtre. Élargissez la période ou changez de zone.")
    else:
        render_hero(zone, ts, int(status.get("rows", 0)))

        c1, c2, c3 = st.columns([1.05, 1, 1])
        with c1, st.container(border=True, key="card1"):
            fig_week, week_mean = chart_week_lollipop(ts)
            card_title("Semaine type")
            st.markdown(f'<p class="sea-big">{nb(week_mean)}<small>MW moyen</small></p>',
                        unsafe_allow_html=True)
            st.plotly_chart(fig_week, width="stretch", config={"displayModeBar": False})
        with c2, st.container(border=True, key="card2"):
            card_title("Heure de pointe")
            st.plotly_chart(chart_peak_ring(ts), width="stretch", config={"displayModeBar": False})
            render_seasons(ts)
        with c3:
            render_peak_days(ts)

        with st.container(border=True, key="card3"):
            card_title("Évolution de la charge",
                       f"Zone {zone} · moyenne journalière, plage min–max en jaune · point jaune = pointe")
            st.plotly_chart(chart_timeseries(ts), width="stretch")

        left, right = st.columns(2)
        with left, st.container(border=True, key="card4"):
            card_title("Jour × heure", "Charge moyenne · plus la case est foncée, plus la demande est forte")
            st.plotly_chart(chart_heatmap(ts), width="stretch", config={"displayModeBar": False})
        with right, st.container(border=True, key="card5"):
            rank = fetch_zone_ranking(start_s, end_s, limit=12)
            card_title("Classement des zones", "Charge moyenne · zone choisie en jaune")
            if rank.empty:
                st.info("Pas de données comparatives.")
            else:
                st.plotly_chart(chart_ranking(rank, zone), width="stretch", config={"displayModeBar": False})

    st.markdown(
        f'<div class="sea-foot">UPC-FASI 2026 · Groupe 4 · ENTSO-E Actual Load · '
        f"Projet {os.getenv('GCP_PROJECT_ID', 'n/d')} · Dataset "
        f"{os.getenv('STREAMLIT_BQ_DATASET', os.getenv('BQ_GOLD_DATASET', 'sea_gold'))}</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()

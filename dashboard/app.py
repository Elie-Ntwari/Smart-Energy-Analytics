"""
Smart Energy Analytics — Electricity Load Monitoring
Lecture exclusive BigQuery GOLD (fact_electricity_load).
"""

from __future__ import annotations

import os
from datetime import date, timedelta

import plotly.express as px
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

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
h1, h2, h3 { font-family: 'Fraunces', Georgia, serif !important; }
.sea-hero {
  background: linear-gradient(145deg, #0B1C24 0%, #143040 55%, #0B1C24 100%);
  border: 1px solid rgba(196,122,17,0.35);
  border-radius: 18px; padding: 1.6rem 1.8rem; margin-bottom: 1.2rem;
}
.sea-hero h1 { margin: 0 0 0.35rem 0; font-size: 2rem; color: #F4F7F9; }
.sea-hero p { margin: 0; color: #B7C7D1; max-width: 52rem; }
.sea-empty {
  padding: 2.5rem 1.5rem; text-align: center;
  border: 1px dashed rgba(183,199,209,0.35); border-radius: 16px;
  background: rgba(19,42,54,0.55);
}
</style>
""",
    unsafe_allow_html=True,
)


def render_hero() -> None:
    st.markdown(
        """
        <div class="sea-hero">
          <h1>Electricity Load Monitoring</h1>
          <p>
            Analyse de la charge électrique réelle (ENTSO-E Actual Load) —
            profils temporels, pics et comparaisons entre zones et pays.
            Unité : <strong>MW</strong> (puissance). Ne pas confondre avec MWh.
          </p>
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
          <p style="margin-top:1rem;color:#B7C7D1;text-align:left;max-width:36rem;margin-left:auto;margin-right:auto">
            1. <code>make launch</code> ou <code>scripts/launch.ps1</code> / <code>launch.sh</code><br/>
            2. Kestra → importer les flows namespace <code>sea</code><br/>
            3. Flow <code>06_pipeline_full</code> avec <code>ingest_mode=sample_5</code> ou <code>all</code><br/>
            4. Recharger cette page
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    render_hero()
    status = probe_gold()
    if not status.get("ok"):
        if status.get("reason") == "unavailable":
            st.error("BigQuery inaccessible. Vérifiez credentials et projet GCP.")
            st.code(status.get("error", ""), language="text")
        else:
            render_empty(status.get("reason", "unknown"), status.get("error", ""))
        return

    with st.sidebar:
        st.subheader("Filtres")
        st.caption("Lecture GOLD uniquement — grain zone × timestamp")
        default_end = date(2024, 12, 31)
        default_start = date(2024, 1, 1)
        start = st.date_input("Début", value=default_start)
        end = st.date_input("Fin", value=default_end)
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
        zone = st.selectbox("Zone électrique", zones)
        resolution = st.selectbox("Résolution", ["(toutes)", "PT15M", "PT30M", "PT60M"])
        st.metric("Lignes table Gold (estim.)", f"{status.get('rows', 0):,}")

    start_s = start.isoformat()
    end_s = (end + timedelta(days=1)).isoformat()
    res = None if resolution == "(toutes)" else resolution

    ts = fetch_timeseries(zone, start_s, end_s, res)
    st.subheader("1 · Évolution de la charge")
    st.caption(f"Zone {zone} — load (MW)")

    if ts.empty:
        st.info("Aucune série pour ce filtre. Élargissez la période ou changez de zone.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Moyenne (MW)", f"{ts['load_mw'].mean():.1f}")
        c2.metric("Maximum (MW)", f"{ts['load_mw'].max():.1f}")
        c3.metric("Minimum (MW)", f"{ts['load_mw'].min():.1f}")
        peak_hour = ts.loc[ts["load_mw"].idxmax(), "timestamp_utc"]
        c4.metric("Pic (horodatage)", str(peak_hour)[:16])

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=ts["timestamp_utc"],
                y=ts["load_mw"],
                name="Load (MW)",
                line=dict(color="#C47A11", width=2),
            )
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=380,
            margin=dict(l=20, r=20, t=30, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

        ts2 = ts.copy()
        ts2["hour"] = pd_hour(ts2["timestamp_utc"])
        hourly = ts2.groupby("hour", as_index=False)["load_mw"].mean()
        fig_h = px.bar(hourly, x="hour", y="load_mw", title="Profil horaire moyen (MW)")
        fig_h.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=300)
        st.plotly_chart(fig_h, use_container_width=True)

    st.subheader("2 · Classement des zones")
    st.caption("Charge moyenne sur la période — ne pas sommer les zones sans vérifier les périmètres.")
    rank = fetch_zone_ranking(start_s, end_s, limit=20)
    if rank.empty:
        st.info("Pas de données comparatives.")
    else:
        fig_c = px.bar(
            rank,
            x="zone_key",
            y="avg_mw",
            color="max_mw",
            hover_data=["country_code", "n"],
            labels={"avg_mw": "Moyenne (MW)", "zone_key": "Zone"},
            color_continuous_scale=["#143040", "#C47A11"],
        )
        fig_c.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=380)
        st.plotly_chart(fig_c, use_container_width=True)

    st.divider()
    st.caption(
        f"UPC-FASI 2026 · Groupe 4 · ENTSO-E Actual Load · "
        f"Projet : {os.getenv('GCP_PROJECT_ID', 'n/d')} · "
        f"Dataset : {os.getenv('STREAMLIT_BQ_DATASET', os.getenv('BQ_GOLD_DATASET', 'sea_gold'))}"
    )


def pd_hour(series):
    import pandas as pd

    return pd.to_datetime(series).dt.hour


if __name__ == "__main__":
    main()

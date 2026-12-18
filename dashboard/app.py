"""
Smart Energy Analytics — Dashboard Streamlit
Lit exclusivement les tables GOLD BigQuery.
Terrain expérimental : HEEW / Arizona State University (USA).
"""

from __future__ import annotations

import os
from datetime import date, timedelta

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from lib.bq import (
    BigQueryUnavailableError,
    fetch_building_comparison,
    fetch_building_timeseries,
    list_buildings,
    probe_gold,
)
from lib.forecast import short_term_forecast

st.set_page_config(
    page_title="Smart Energy Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
h1, h2, h3 { font-family: 'Fraunces', Georgia, serif !important; letter-spacing: -0.02em; }
.sea-hero {
  background: radial-gradient(1200px 500px at 10% -10%, #1a4a5c 0%, transparent 55%),
              linear-gradient(145deg, #0B1C24 0%, #143040 55%, #0B1C24 100%);
  border: 1px solid rgba(196,122,17,0.35);
  border-radius: 18px;
  padding: 1.6rem 1.8rem;
  margin-bottom: 1.2rem;
}
.sea-hero h1 { margin: 0 0 0.35rem 0; font-size: 2.1rem; color: #F4F7F9; }
.sea-hero p { margin: 0; color: #B7C7D1; max-width: 52rem; }
.sea-badge {
  display: inline-block; margin-top: 0.8rem; padding: 0.25rem 0.7rem;
  border: 1px solid rgba(196,122,17,0.55); color: #E8C07D; border-radius: 999px;
  font-size: 0.78rem; letter-spacing: 0.04em; text-transform: uppercase;
}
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
          <h1>Smart Energy Analytics</h1>
          <p>
            Profils horaires, comparaisons et scénarios sur le dataset expérimental
            <strong>HEEW</strong> (Arizona State University, États-Unis).
            Outil d'analyse à l'échelle des bâtiments — pas un pilotage du réseau SNEL.
          </p>
          <div class="sea-badge">Groupe 4 · UPC-FASI · 2026 · Données ASU / USA</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(reason: str, detail: str = "") -> None:
    st.markdown(
        f"""
        <div class="sea-empty">
          <h2>Aucune donnée GOLD disponible</h2>
          <p>Statut : <code>{reason}</code></p>
          <p>{detail}</p>
          <p style="margin-top:1rem;color:#B7C7D1">
            1. Configurez <code>.env</code> et le secret Kestra<br/>
            2. Provisionnez GCP (<code>terraform apply</code>)<br/>
            3. Démarrez Kestra et lancez manuellement <code>06_pipeline_full</code><br/>
            4. Rechargez ce dashboard
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    render_hero()

    with st.sidebar:
        st.subheader("Filtres")
        st.caption("Lecture BigQuery GOLD uniquement")
        default_end = date(2022, 12, 31)
        default_start = date(2022, 1, 1)
        start = st.date_input("Début", value=default_start)
        end = st.date_input("Fin", value=default_end)
        if start >= end:
            st.error("La date de début doit précéder la fin.")
            return

    status = probe_gold()
    if not status.get("ok"):
        if status.get("reason") == "unavailable":
            st.error("BigQuery inaccessible. Vérifiez les credentials et le projet GCP.")
            st.code(status.get("error", ""), language="text")
        else:
            render_empty_state(
                status.get("reason", "unknown"),
                detail=status.get("error", "Lancez le pipeline Kestra pour peupler sea_gold."),
            )
        return

    try:
        buildings = list_buildings()
    except BigQueryUnavailableError as exc:
        st.error(f"BigQuery inaccessible : {exc}")
        return

    if not buildings:
        render_empty_state("empty_buildings", "Table Gold présente mais sans building_id.")
        return

    with st.sidebar:
        building = st.selectbox("Bâtiment", buildings)
        st.metric("Lignes estimées (table)", f"{status.get('rows', 0):,}")

    start_s = start.isoformat()
    end_s = (end + timedelta(days=1)).isoformat()

    # ---- KPIs + série temporelle
    ts = fetch_building_timeseries(building, start_s, end_s)
    st.subheader("1 · Profil temporel de consommation")
    st.caption(f"Bâtiment {building} — Electricity (kW), données HEEW ASU/USA")

    if ts.empty:
        st.info("Aucune série pour ce filtre. Élargissez la période ou changez de bâtiment.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Moyenne (kW)", f"{ts['electricity_kw'].mean():.2f}")
        c2.metric("Pointe (kW)", f"{ts['electricity_kw'].max():.2f}")
        c3.metric("PV moyen (kW)", f"{ts['pv_kw'].mean():.2f}" if ts["pv_kw"].notna().any() else "n/d")
        peak_avg = ts["electricity_kw"].max() / ts["electricity_kw"].mean() if ts["electricity_kw"].mean() else None
        c4.metric("Pointe / moyenne", f"{peak_avg:.2f}" if peak_avg else "n/d")

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=ts["ts_hour"],
                y=ts["electricity_kw"],
                name="Electricity (kW)",
                line=dict(color="#C47A11", width=2),
            )
        )
        if ts["pv_kw"].notna().any():
            fig.add_trace(
                go.Scatter(
                    x=ts["ts_hour"],
                    y=ts["pv_kw"],
                    name="PV (kW)",
                    line=dict(color="#2E8B57", width=1.5),
                )
            )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(19,42,54,0.35)",
            height=380,
            margin=dict(l=20, r=20, t=30, b=20),
            legend=dict(orientation="h"),
        )
        st.plotly_chart(fig, use_container_width=True)

        # Profil horaire moyen
        ts = ts.copy()
        ts["hour"] = pd_to_hour(ts["ts_hour"])
        hourly = ts.groupby("hour", as_index=False)["electricity_kw"].mean()
        fig_h = px.bar(
            hourly,
            x="hour",
            y="electricity_kw",
            labels={"hour": "Heure", "electricity_kw": "kW moyen"},
            title="Profil horaire moyen",
        )
        fig_h.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=300)
        st.plotly_chart(fig_h, use_container_width=True)

    # ---- Comparaison catégorielle
    st.subheader("2 · Comparaison entre bâtiments")
    st.caption("Consommation électrique moyenne sur la période (top 20)")
    cmp_df = fetch_building_comparison(start_s, end_s, limit=20)
    if cmp_df.empty:
        st.info("Pas de données comparatives pour cette période.")
    else:
        fig_c = px.bar(
            cmp_df,
            x="building_id",
            y="avg_electricity_kw",
            color="max_electricity_kw",
            labels={
                "building_id": "Bâtiment",
                "avg_electricity_kw": "Moyenne (kW)",
                "max_electricity_kw": "Pointe (kW)",
            },
            color_continuous_scale=["#143040", "#C47A11"],
        )
        fig_c.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=380)
        st.plotly_chart(fig_c, use_container_width=True)

    # ---- Prévision
    st.subheader("3 · Prévision à court terme (simulation)")
    if not ts.empty:
        fc = short_term_forecast(ts)
        if fc is None:
            st.warning("Série trop courte pour une prévision train/test.")
        else:
            st.info(fc["disclaimer"])
            st.metric("MAE (test temporel)", f"{fc['mae']:.3f} kW")
            fig_f = px.line(
                fc["forecast"],
                x="ts_hour",
                y="forecast_kw",
                labels={"forecast_kw": "Prévision (kW)", "ts_hour": "Horodatage"},
                title="Horizon 24 h — prévision (non mesurée)",
            )
            fig_f.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=320)
            st.plotly_chart(fig_f, use_container_width=True)

    # ---- Scénario simple
    st.subheader("4 · Scénario simple (simulation)")
    st.caption("Réduction hypothétique de la charge — pas une économie observée.")
    reduction = st.slider("Réduction simulée de la demande (%)", 0, 30, 10)
    if not ts.empty and ts["electricity_kw"].notna().any():
        baseline = float(ts["electricity_kw"].sum())
        simulated = baseline * (1 - reduction / 100.0)
        a, b = st.columns(2)
        a.metric("Énergie estimée période (kWh≈∑kW)", f"{baseline:,.0f}")
        b.metric("Après scénario (simulation)", f"{simulated:,.0f}", delta=f"-{reduction}% simulé")
        st.warning("Simulation illustrative uniquement — pas un résultat mesuré sur site.")

    st.divider()
    st.caption(
        "UPC-FASI 2026 · Groupe 4 · Dataset HEEW (Dong et al., 2025) · "
        f"Projet GCP : {os.getenv('GCP_PROJECT_ID', 'n/d')} · Dataset : {os.getenv('STREAMLIT_BQ_DATASET', os.getenv('BQ_GOLD_DATASET', 'sea_gold'))}"
    )


def pd_to_hour(series):
    import pandas as pd

    return pd.to_datetime(series).dt.hour


if __name__ == "__main__":
    main()

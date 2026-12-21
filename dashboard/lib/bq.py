"""
Lecture BigQuery GOLD pour le dashboard Streamlit.

Le dashboard ne lit que les marts produits par dbt (dataset GOLD) :
  - fact_electricity_load (partition mensuelle sur observation_date,
    cluster zone_key / country_code / resolution)
  - dim_zone, dim_country

Les requêtes filtrent toujours sur observation_date pour profiter du
partitionnement, et sur zone_key / country_code pour profiter du clustering.
Toutes les valeurs venant de l'utilisateur passent par des paramètres
BigQuery (pas de concaténation dans le SQL).
"""

from __future__ import annotations

import os
from typing import Any

import pandas as pd

try:  # Streamlit est présent en production ; les tests peuvent s'en passer.
    import streamlit as st

    _CACHE_TTL = int(os.getenv("STREAMLIT_CACHE_TTL_SECONDS", "600"))
    _cache_data = st.cache_data(ttl=_CACHE_TTL, show_spinner=False)
    _cache_resource = st.cache_resource(show_spinner=False)
except Exception:  # noqa: BLE001  # pragma: no cover - chemin sans Streamlit

    def _identity(func):
        return func

    _cache_data = _identity
    _cache_resource = _identity


FACT_TABLE = "fact_electricity_load"
ZONE_TABLE = "dim_zone"
COUNTRY_TABLE = "dim_country"
VALID_RESOLUTIONS = ("PT15M", "PT30M", "PT60M")


class BigQueryUnavailableError(RuntimeError):
    """BigQuery injoignable (credentials, projet, réseau ou table absente)."""


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------


def _secret(key: str):
    """Valeur des secrets Streamlit (Streamlit Community Cloud), None en local."""
    try:
        import streamlit as st

        return st.secrets.get(key)
    except Exception:  # noqa: BLE001 - pas de secrets.toml en local ou en test
        return None


def project_id() -> str | None:
    sa = _secret("gcp_service_account")
    return os.getenv("GCP_PROJECT_ID") or _secret("GCP_PROJECT_ID") or (sa or {}).get("project_id")


def gold_dataset() -> str:
    return os.getenv("STREAMLIT_BQ_DATASET") or os.getenv("BQ_GOLD_DATASET") or "sea_gold"


def location() -> str:
    return os.getenv("BQ_LOCATION") or os.getenv("GCP_LOCATION") or "US"


def table_ref(table: str) -> str:
    """Nom complet `projet.dataset.table` (le projet est obligatoire)."""
    project = project_id()
    if not project:
        raise BigQueryUnavailableError("Variable GCP_PROJECT_ID absente.")
    return f"`{project}.{gold_dataset()}.{table}`"


# ---------------------------------------------------------------------------
# Construction des requêtes (fonctions pures, testées sans BigQuery)
# ---------------------------------------------------------------------------


def build_timeseries_query(resolution: str | None) -> str:
    resolution_filter = "and resolution = @resolution" if resolution else ""
    return f"""
select timestamp_utc, load_mw, resolution
from {table_ref(FACT_TABLE)}
where zone_key = @zone
  and observation_date >= date(@start_ts)
  and observation_date < date_add(date(@end_ts), interval 1 day)
  and timestamp_utc >= @start_ts
  and timestamp_utc < @end_ts
  {resolution_filter}
order by timestamp_utc
"""


def build_zone_ranking_query() -> str:
    return f"""
select
  zone_key,
  any_value(country_code) as country_code,
  avg(load_mw) as avg_mw,
  max(load_mw) as max_mw,
  count(*) as n
from {table_ref(FACT_TABLE)}
where observation_date >= date(@start_ts)
  and observation_date < date_add(date(@end_ts), interval 1 day)
  and timestamp_utc >= @start_ts
  and timestamp_utc < @end_ts
group by zone_key
order by avg_mw desc
limit @limit
"""


def build_zones_query(country: str | None) -> str:
    country_filter = "where country_code = @country" if country else ""
    return f"""
select distinct zone_key
from {table_ref(ZONE_TABLE)}
{country_filter}
order by zone_key
"""


def build_countries_query() -> str:
    return f"""
select country_code
from {table_ref(COUNTRY_TABLE)}
order by country_code
"""


# ---------------------------------------------------------------------------
# Client et exécution
# ---------------------------------------------------------------------------


@_cache_resource
def _client():
    try:
        from google.cloud import bigquery

        info = _secret("gcp_service_account")
        if info:  # déploiement public : clé dans les secrets Streamlit, jamais dans Git
            from google.oauth2 import service_account

            creds = service_account.Credentials.from_service_account_info(dict(info))
            return bigquery.Client(project=project_id(), location=location(), credentials=creds)
        return bigquery.Client(project=project_id(), location=location())
    except Exception as exc:  # credentials absents, lib manquante, etc.
        raise BigQueryUnavailableError(f"Client BigQuery indisponible : {exc}") from exc


def _params(values: dict[str, Any]) -> list:
    from google.cloud import bigquery

    params = []
    for name, value in values.items():
        if isinstance(value, bool):
            kind = "BOOL"
        elif isinstance(value, int):
            kind = "INT64"
        elif name.endswith("_ts"):
            kind = "TIMESTAMP"
            value = pd.Timestamp(value).tz_localize("UTC").to_pydatetime()
        else:
            kind = "STRING"
        params.append(bigquery.ScalarQueryParameter(name, kind, value))
    return params


def _run(sql: str, values: dict[str, Any] | None = None) -> pd.DataFrame:
    from google.cloud import bigquery

    client = _client()
    config = bigquery.QueryJobConfig(query_parameters=_params(values or {}))
    try:
        return client.query(sql, job_config=config).to_dataframe()
    except Exception as exc:
        raise BigQueryUnavailableError(f"Requête BigQuery en échec : {exc}") from exc


def _validate_resolution(resolution: str | None) -> str | None:
    if resolution is None:
        return None
    if resolution not in VALID_RESOLUTIONS:
        raise ValueError(f"Résolution inconnue : {resolution}")
    return resolution


# ---------------------------------------------------------------------------
# API utilisée par app.py
# ---------------------------------------------------------------------------


def probe_gold() -> dict[str, Any]:
    """
    Vérifie que la table de faits GOLD existe et contient des lignes.

    Retourne un dict : ok (bool), reason (ok | unavailable | missing_table | empty),
    rows (int, estimation issue des métadonnées) et error (str).
    """
    try:
        client = _client()
        table = client.get_table(f"{project_id()}.{gold_dataset()}.{FACT_TABLE}")
    except BigQueryUnavailableError as exc:
        return {"ok": False, "reason": "unavailable", "error": str(exc)}
    except Exception as exc:  # noqa: BLE001 - toute erreur GCP devient un statut affichable
        name = type(exc).__name__
        if name == "NotFound":
            return {
                "ok": False,
                "reason": "missing_table",
                "error": f"{gold_dataset()}.{FACT_TABLE} introuvable (dbt pas encore exécuté ?)",
            }
        return {"ok": False, "reason": "unavailable", "error": f"{name}: {exc}"}

    rows = int(table.num_rows or 0)
    if rows == 0:
        return {"ok": False, "reason": "empty", "rows": 0, "error": "Table GOLD vide."}
    return {"ok": True, "reason": "ok", "rows": rows, "error": ""}


@_cache_data
def list_countries() -> list[str]:
    df = _run(build_countries_query())
    return [c for c in df["country_code"].dropna().astype(str).tolist() if c]


@_cache_data
def list_zones(country: str | None = None) -> list[str]:
    values = {"country": country} if country else {}
    df = _run(build_zones_query(country), values)
    return [z for z in df["zone_key"].dropna().astype(str).tolist() if z]


@_cache_data
def fetch_timeseries(
    zone: str, start: str, end: str, resolution: str | None = None
) -> pd.DataFrame:
    """Série de charge (MW) d'une zone sur [start, end[ (dates ISO)."""
    resolution = _validate_resolution(resolution)
    values: dict[str, Any] = {"zone": zone, "start_ts": start, "end_ts": end}
    if resolution:
        values["resolution"] = resolution
    df = _run(build_timeseries_query(resolution), values)
    if not df.empty:
        df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"], utc=True)
        df["load_mw"] = pd.to_numeric(df["load_mw"], errors="coerce")
        df = df.dropna(subset=["load_mw"]).reset_index(drop=True)
    return df


@_cache_data
def fetch_zone_ranking(start: str, end: str, limit: int = 20) -> pd.DataFrame:
    """Charge moyenne et maximale par zone sur [start, end[, triée par moyenne."""
    values = {"start_ts": start, "end_ts": end, "limit": int(limit)}
    return _run(build_zone_ranking_query(), values)

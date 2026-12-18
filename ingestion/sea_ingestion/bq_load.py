"""
Chargement Bronze (Parquet GCS ou local) → BigQuery RAW.

Stratégie d'idempotence (démonstration académique) :
  WRITE_TRUNCATE sur des tables par type (building / community / region / weather).
Relancer le chargement remplace le contenu RAW sans multiplier les lignes.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from google.cloud import bigquery

from .config import Settings, get_settings


RAW_TABLES = {
    "building": "heew_building_energy_raw",
    "community": "heew_community_energy_raw",
    "region": "heew_region_energy_raw",
    "weather": "heew_weather_raw",
}


def _client(settings: Settings) -> bigquery.Client:
    if settings.credentials_path:
        os.environ.setdefault("GOOGLE_APPLICATION_CREDENTIALS", settings.credentials_path)
    return bigquery.Client(project=settings.project_id or None, location=settings.location)


def load_parquet_uri(
    gcs_uri: str,
    table_id: str,
    *,
    settings: Settings | None = None,
    write_disposition: str = "WRITE_TRUNCATE",
) -> dict[str, Any]:
    settings = settings or get_settings()
    client = _client(settings)
    full_table = f"{settings.project_id}.{settings.bq_raw}.{table_id}"

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition=write_disposition,
        autodetect=True,
    )
    job = client.load_table_from_uri(gcs_uri, full_table, job_config=job_config)
    job.result()
    table = client.get_table(full_table)
    return {
        "table": full_table,
        "gcs_uri": gcs_uri,
        "rows": table.num_rows,
        "write_disposition": write_disposition,
        "status": "loaded",
    }


def load_level_from_gcs(
    level: str,
    *,
    settings: Settings | None = None,
) -> dict[str, Any]:
    settings = settings or get_settings()
    if level not in RAW_TABLES:
        raise ValueError(f"Niveau inconnu: {level}. Attendu: {list(RAW_TABLES)}")
    if not settings.bucket_name:
        raise RuntimeError("GCP_BUCKET_NAME manquant.")

    table = RAW_TABLES[level]
    # Un URI wildcard charge tous les parquet du préfixe
    gcs_uri = f"gs://{settings.bucket_name}/{settings.gcs_parquet_prefix}{level}/*.parquet"
    return load_parquet_uri(gcs_uri, table, settings=settings)


def load_all_levels(*, settings: Settings | None = None) -> list[dict[str, Any]]:
    settings = settings or get_settings()
    return [load_level_from_gcs(level, settings=settings) for level in RAW_TABLES]


def load_local_parquet_dir(
    local_dir: Path,
    table_id: str,
    *,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """Chargement de secours depuis des Parquet locaux (hors GCS)."""
    settings = settings or get_settings()
    client = _client(settings)
    full_table = f"{settings.project_id}.{settings.bq_raw}.{table_id}"
    files = sorted(local_dir.glob("*.parquet"))
    if not files:
        return {"table": full_table, "status": "no_files", "rows": 0}

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition="WRITE_TRUNCATE",
        autodetect=True,
    )
    # Charge le premier puis append les suivants
    with files[0].open("rb") as fh:
        job = client.load_table_from_file(fh, full_table, job_config=job_config)
        job.result()
    if len(files) > 1:
        append_cfg = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.PARQUET,
            write_disposition="WRITE_APPEND",
            autodetect=True,
        )
        for f in files[1:]:
            with f.open("rb") as fh:
                job = client.load_table_from_file(fh, full_table, job_config=append_cfg)
                job.result()
    table = client.get_table(full_table)
    return {"table": full_table, "status": "loaded_local", "rows": table.num_rows, "files": len(files)}

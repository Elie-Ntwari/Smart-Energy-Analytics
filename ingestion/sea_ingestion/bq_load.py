"""
Chargement Bronze Parquet GCS → BigQuery RAW (ENTSO-E Actual Load).

Stratégie complète : staging → vérif → WRITE_TRUNCATE table cible.
Refuse le chargement si aucun Parquet / manifeste non SUCCESS.
"""

from __future__ import annotations

import json
import os
from typing import Any

from google.cloud import bigquery, storage

from .config import RAW_STAGING_TABLE, RAW_TABLE, Settings, get_settings


def _bq(settings: Settings) -> bigquery.Client:
    if settings.credentials_path:
        os.environ.setdefault("GOOGLE_APPLICATION_CREDENTIALS", settings.credentials_path)
    return bigquery.Client(project=settings.project_id or None, location=settings.location)


def _gcs(settings: Settings) -> storage.Client:
    if settings.credentials_path:
        os.environ.setdefault("GOOGLE_APPLICATION_CREDENTIALS", settings.credentials_path)
    return storage.Client(project=settings.project_id or None)


def list_bronze_parquet_uris(*, settings: Settings | None = None) -> list[str]:
    settings = settings or get_settings()
    if not settings.bucket_name:
        raise RuntimeError("GCP_BUCKET_NAME manquant.")
    client = _gcs(settings)
    uris: list[str] = []
    for blob in client.list_blobs(settings.bucket_name, prefix=settings.gcs_parquet_prefix):
        if blob.name.lower().endswith(".parquet"):
            uris.append(f"gs://{settings.bucket_name}/{blob.name}")
    return uris


def load_manifest_from_gcs(*, settings: Settings | None = None) -> dict[str, Any] | None:
    settings = settings or get_settings()
    client = _gcs(settings)
    blob = client.bucket(settings.bucket_name).blob(
        f"{settings.gcs_manifests_prefix}manifest_latest.json"
    )
    if not blob.exists():
        return None
    return json.loads(blob.download_as_text(encoding="utf-8"))


def load_entsoe_actual_load(*, settings: Settings | None = None) -> dict[str, Any]:
    settings = settings or get_settings()
    uris = list_bronze_parquet_uris(settings=settings)
    if not uris:
        raise FileNotFoundError(
            f"Aucun Parquet sous gs://{settings.bucket_name}/{settings.gcs_parquet_prefix}\n"
            "Exécuter le flow 02 (ingestion Bronze) avant le flow 03."
        )

    manifest = load_manifest_from_gcs(settings=settings)
    if manifest is not None and manifest.get("status") != "SUCCESS":
        raise RuntimeError(
            f"Manifeste Bronze status={manifest.get('status')!r} — "
            "chargement BQ refusé tant que l'ingestion n'est pas SUCCESS."
        )

    client = _bq(settings)
    staging = f"{settings.project_id}.{settings.bq_raw}.{RAW_STAGING_TABLE}"
    target = f"{settings.project_id}.{settings.bq_raw}.{RAW_TABLE}"
    # URIs explicites : BigQuery n'accepte pas le glob récursif ** (404).
    # Les shards sont sous parquet/snapshot_date=…/commit=…/*.parquet.

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition="WRITE_TRUNCATE",
        autodetect=True,
    )
    print(
        f"Load staging {staging} depuis {len(uris)} URI(s) explicites "
        f"(préfixe gs://{settings.bucket_name}/{settings.gcs_parquet_prefix})",
        flush=True,
    )
    for uri in uris:
        print(f"  {uri}", flush=True)
    job = client.load_table_from_uri(uris, staging, job_config=job_config)
    job.result()
    staging_table = client.get_table(staging)
    rows = staging_table.num_rows

    if manifest and manifest.get("total_rows"):
        expected = int(manifest["total_rows"])
        # Tolérance : skipped_existing peuvent avoir rows=None → compare seulement si > 0
        if expected > 0 and rows == 0:
            raise RuntimeError("Staging BQ vide alors que le manifeste annonce des lignes.")

    # Remplacement atomique logique : recreate target from staging
    client.query(
        f"CREATE OR REPLACE TABLE `{target}` AS SELECT * FROM `{staging}`"
    ).result()
    target_table = client.get_table(target)

    result = {
        "table": target,
        "staging": staging,
        "gcs_uris": uris,
        "parquet_files_listed": len(uris),
        "rows": target_table.num_rows,
        "manifest_status": (manifest or {}).get("status"),
        "manifest_total_rows": (manifest or {}).get("total_rows"),
        "status": "loaded",
    }
    print(f"RAW OK : {target} rows={target_table.num_rows}", flush=True)
    return result

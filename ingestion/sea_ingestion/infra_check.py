"""Vérification idempotente des ressources GCP (bucket + datasets BQ)."""

from __future__ import annotations

import os
from typing import Any

from google.cloud import bigquery, storage

from .config import Settings, get_settings


def check_gcp_resources(*, settings: Settings | None = None) -> dict[str, Any]:
    settings = settings or get_settings()
    if settings.credentials_path:
        os.environ.setdefault("GOOGLE_APPLICATION_CREDENTIALS", settings.credentials_path)
    if not settings.project_id:
        raise RuntimeError("GCP_PROJECT_ID manquant.")
    if not settings.bucket_name:
        raise RuntimeError("GCP_BUCKET_NAME manquant.")

    st = storage.Client(project=settings.project_id)
    bq = bigquery.Client(project=settings.project_id, location=settings.location)

    bucket = st.lookup_bucket(settings.bucket_name)
    datasets = {
        settings.bq_raw: None,
        settings.bq_silver: None,
        settings.bq_gold: None,
    }
    for ds_id in list(datasets.keys()):
        try:
            datasets[ds_id] = bq.get_dataset(f"{settings.project_id}.{ds_id}")
        except Exception:
            datasets[ds_id] = None

    ok = bucket is not None and all(v is not None for v in datasets.values())
    result = {
        "ok": ok,
        "project_id": settings.project_id,
        "bucket": settings.bucket_name,
        "bucket_exists": bucket is not None,
        "datasets": {k: v is not None for k, v in datasets.items()},
    }
    if not ok:
        missing = []
        if not result["bucket_exists"]:
            missing.append(f"bucket gs://{settings.bucket_name}")
        for k, exists in result["datasets"].items():
            if not exists:
                missing.append(f"dataset {k}")
        result["missing"] = missing
        result["hint"] = (
            "Exécuter le flow Kestra 00_infrastructure_setup avec "
            "terraform_action=apply et confirm_apply=true après revue du plan."
        )
    return result

"""Upload idempotent vers GCS Bronze."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from google.cloud import storage

from .config import Settings, get_settings
from .hashing import sha256_file


def _client(settings: Settings) -> storage.Client:
    if settings.credentials_path:
        os.environ.setdefault("GOOGLE_APPLICATION_CREDENTIALS", settings.credentials_path)
    return storage.Client(project=settings.project_id or None)


def list_parquet_blobs_named(
    filename: str,
    *,
    settings: Settings | None = None,
) -> list[str]:
    """Objets Parquet Bronze dont le nom de fichier est `filename`."""
    settings = settings or get_settings()
    if not settings.bucket_name:
        return []
    client = _client(settings)
    suffix = f"/{filename}"
    names: list[str] = []
    for blob in client.list_blobs(settings.bucket_name, prefix=settings.gcs_parquet_prefix):
        if blob.name.endswith(suffix):
            names.append(blob.name)
    return names


def blob_exists(gcs_blob_name: str, *, settings: Settings | None = None) -> bool:
    """True si l'objet existe déjà dans le bucket Bronze."""
    settings = settings or get_settings()
    if not settings.bucket_name:
        return False
    client = _client(settings)
    blob = client.bucket(settings.bucket_name).blob(gcs_blob_name)
    return bool(blob.exists())


def upload_file(
    local_path: Path,
    gcs_blob_name: str,
    *,
    settings: Settings | None = None,
    skip_if_same_size: bool = True,
) -> dict[str, Any]:
    settings = settings or get_settings()
    if not settings.bucket_name:
        raise RuntimeError("GCP_BUCKET_NAME manquant dans l'environnement.")

    client = _client(settings)
    bucket = client.bucket(settings.bucket_name)
    blob = bucket.blob(gcs_blob_name)

    local_size = local_path.stat().st_size
    local_hash = sha256_file(local_path)

    if skip_if_same_size and blob.exists():
        blob.reload()
        if blob.size == local_size:
            return {
                "local": str(local_path),
                "gs_uri": f"gs://{settings.bucket_name}/{gcs_blob_name}",
                "status": "skipped_existing",
                "sha256": local_hash,
                "size_bytes": local_size,
            }

    blob.metadata = {"sha256": local_hash, "source_file": local_path.name}
    blob.upload_from_filename(str(local_path))
    return {
        "local": str(local_path),
        "gs_uri": f"gs://{settings.bucket_name}/{gcs_blob_name}",
        "status": "uploaded",
        "sha256": local_hash,
        "size_bytes": local_size,
    }


def upload_tree(
    local_dir: Path,
    gcs_prefix: str,
    *,
    pattern: str = "**/*",
    settings: Settings | None = None,
) -> list[dict[str, Any]]:
    settings = settings or get_settings()
    results: list[dict[str, Any]] = []
    for path in sorted(local_dir.glob(pattern)):
        if not path.is_file():
            continue
        if path.name == ".keep":
            continue
        rel = path.relative_to(local_dir).as_posix()
        blob_name = f"{gcs_prefix.rstrip('/')}/{rel}"
        results.append(upload_file(path, blob_name, settings=settings))
    return results

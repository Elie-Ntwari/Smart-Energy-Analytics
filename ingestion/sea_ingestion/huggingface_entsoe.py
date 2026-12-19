"""
Client Hugging Face — découverte et téléchargement ENTSO-E Actual Load.

Repo : hsilvosa/entsoe-day-ahead
Config utilisée : actual_load uniquement (pas day_ahead_prices).
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from huggingface_hub import HfApi, hf_hub_download, list_repo_files

from .config import Settings, get_settings

ACTUAL_LOAD_PREFIX = "data/actual_load/"


def resolve_revision(repo_id: str, revision: str) -> str:
    """Résout une révision (branche/tag) en commit SHA reproductible."""
    api = HfApi()
    info = api.repo_info(repo_id=repo_id, repo_type="dataset", revision=revision)
    sha = getattr(info, "sha", None) or revision
    return str(sha)


def list_actual_load_files(
    *,
    settings: Settings | None = None,
    revision: str | None = None,
) -> dict[str, Any]:
    """
    Liste les Parquet sous data/actual_load/ pour une révision donnée.
    Ne code pas en dur les noms de shards.
    """
    settings = settings or get_settings()
    rev_input = revision or settings.hf_revision
    sha = resolve_revision(settings.hf_repo_id, rev_input)
    all_files = list_repo_files(
        repo_id=settings.hf_repo_id,
        repo_type="dataset",
        revision=sha,
    )
    parquet_files = sorted(
        f
        for f in all_files
        if f.replace("\\", "/").startswith(ACTUAL_LOAD_PREFIX)
        and f.lower().endswith(".parquet")
    )
    api = HfApi()
    detailed: list[dict[str, Any]] = []
    for path in parquet_files:
        size = None
        try:
            meta = api.get_paths_info(
                repo_id=settings.hf_repo_id,
                paths=[path],
                repo_type="dataset",
                revision=sha,
            )
            if meta:
                size = getattr(meta[0], "size", None)
        except Exception:
            size = None
        detailed.append({"path": path, "name": Path(path).name, "size": size})

    return {
        "repo_id": settings.hf_repo_id,
        "config": settings.hf_config,
        "revision_requested": rev_input,
        "commit_sha": sha,
        "file_count": len(detailed),
        "files": detailed,
    }


def download_file(
    repo_path: str,
    dest_dir: Path,
    *,
    settings: Settings | None = None,
    revision: str,
    max_attempts: int = 5,
) -> Path:
    """Télécharge un fichier HF vers dest_dir avec retry/backoff."""
    settings = settings or get_settings()
    dest_dir.mkdir(parents=True, exist_ok=True)
    last_err: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            local = hf_hub_download(
                repo_id=settings.hf_repo_id,
                filename=repo_path,
                repo_type="dataset",
                revision=revision,
                local_dir=str(dest_dir),
            )
            return Path(local)
        except Exception as exc:
            last_err = exc
            wait = min(2**attempt, 60)
            print(
                f"  retry {attempt}/{max_attempts} {repo_path}: {exc} — wait {wait}s",
                flush=True,
            )
            time.sleep(wait)
    raise RuntimeError(f"Échec download {repo_path}: {last_err}")

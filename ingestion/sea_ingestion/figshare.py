"""
Client Figshare minimal pour métadonnées et téléchargement reprenable.

Article HEEW : https://doi.org/10.6084/m9.figshare.28425647
API : https://api.figshare.com/v2/articles/{id}
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests

from .config import Settings, get_settings
from .hashing import sha256_file

FIGSHARE_API = "https://api.figshare.com/v2"


def fetch_article_metadata(article_id: str | None = None, settings: Settings | None = None) -> dict[str, Any]:
    settings = settings or get_settings()
    aid = article_id or settings.figshare_article_id
    url = f"{FIGSHARE_API}/articles/{aid}"
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    return resp.json()


def save_metadata(meta: dict[str, Any], out_dir: Path, settings: Settings | None = None) -> Path:
    settings = settings or get_settings()
    out_dir.mkdir(parents=True, exist_ok=True)
    accessed = datetime.now(timezone.utc).isoformat()
    payload = {
        "accessed_at_utc": accessed,
        "article_doi": settings.article_doi,
        "figshare_doi": settings.figshare_doi,
        "figshare_article_id": settings.figshare_article_id,
        "disclaimer": (
            "HEEW originates from Arizona State University (USA). "
            "Not Congolese building or SNEL grid data."
        ),
        "figshare": meta,
    }
    path = out_dir / "figshare_article_metadata.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def list_downloadable_files(meta: dict[str, Any]) -> list[dict[str, Any]]:
    files = meta.get("files") or []
    return [
        {
            "id": f.get("id"),
            "name": f.get("name"),
            "size": f.get("size"),
            "download_url": f.get("download_url"),
            "computed_md5": f.get("computed_md5"),
        }
        for f in files
    ]


def _download_with_resume(url: str, dest: Path, chunk_size: int = 1024 * 1024) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    temp = dest.with_suffix(dest.suffix + ".part")
    headers: dict[str, str] = {}
    mode = "wb"
    existing = 0
    if temp.exists():
        existing = temp.stat().st_size
        if existing > 0:
            headers["Range"] = f"bytes={existing}-"
            mode = "ab"

    with requests.get(url, stream=True, headers=headers, timeout=120) as resp:
        # Si le serveur ignore Range, recommencer
        if existing and resp.status_code == 200:
            mode = "wb"
            existing = 0
        resp.raise_for_status()
        with temp.open(mode) as fh:
            for chunk in resp.iter_content(chunk_size=chunk_size):
                if chunk:
                    fh.write(chunk)
    temp.replace(dest)


def download_files(
    meta: dict[str, Any],
    dest_dir: Path,
    *,
    allow_download: bool | None = None,
    settings: Settings | None = None,
    name_filter: str | None = None,
) -> list[dict[str, Any]]:
    """
    Télécharge les fichiers Figshare de façon reprenable.

    name_filter: sous-chaîne optionnelle (ex. 'BN001' ou 'weather') pour un
    téléchargement partiel d'inspection — pas le dataset complet.
    """
    settings = settings or get_settings()
    allowed = settings.allow_download if allow_download is None else allow_download
    if not allowed:
        raise RuntimeError(
            "Téléchargement refusé : HEEW_ALLOW_DOWNLOAD=false. "
            "Passez --allow-download ou définissez HEEW_ALLOW_DOWNLOAD=true "
            "uniquement pour une exécution volontaire."
        )

    results: list[dict[str, Any]] = []
    for fmeta in list_downloadable_files(meta):
        name = fmeta.get("name") or "unknown"
        if name_filter and name_filter.lower() not in name.lower():
            continue
        url = fmeta.get("download_url")
        if not url:
            continue
        dest = dest_dir / name
        if dest.exists() and dest.stat().st_size > 0:
            digest = sha256_file(dest)
            results.append(
                {
                    "name": name,
                    "path": str(dest),
                    "status": "skipped_existing",
                    "sha256": digest,
                    "size": dest.stat().st_size,
                    "source_url_host": urlparse(url).netloc,
                }
            )
            continue
        _download_with_resume(url, dest)
        digest = sha256_file(dest)
        results.append(
            {
                "name": name,
                "path": str(dest),
                "status": "downloaded",
                "sha256": digest,
                "size": dest.stat().st_size,
                "source_url_host": urlparse(url).netloc,
                "figshare_md5": fmeta.get("computed_md5"),
            }
        )
    return results

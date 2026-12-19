"""
Pipeline Bronze ENTSO-E Actual Load.

Découverte HF → download → validate Parquet → upload GCS → manifeste.
SUCCESS du manifeste uniquement si tous les shards attendus sont OK.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from .config import Settings, get_settings
from .entsoe_validate import validate_parquet_file
from .gcs_upload import blob_exists, upload_file, upload_tree
from .hashing import sha256_file
from .huggingface_entsoe import download_file, list_actual_load_files
from .manifest import build_manifest, is_success_manifest, write_manifest
from .report import build_ingestion_report, write_report


def ensure_work_dirs(settings: Settings) -> dict[str, Path]:
    raw = settings.local_raw_dir
    reports = settings.local_reports_dir
    for d in (raw, reports, reports / "manifests"):
        d.mkdir(parents=True, exist_ok=True)
    return {"raw": raw, "reports": reports}


def run_inspection(*, settings: Settings | None = None, revision: str | None = None) -> dict[str, Any]:
    settings = settings or get_settings()
    dirs = ensure_work_dirs(settings)
    discovery = list_actual_load_files(settings=settings, revision=revision)
    out = dirs["reports"] / "manifests" / "manifest_preliminary.json"
    write_manifest(
        build_manifest(discovery=discovery, files=discovery["files"], status="PRELIMINARY"),
        out,
    )
    write_report(
        build_ingestion_report(stage="inspect", details=discovery),
        dirs["reports"] / "report_inspect.json",
    )
    print(
        f"Inspection : {discovery['file_count']} parquet(s) — "
        f"commit {discovery['commit_sha'][:12]}… → {out}",
        flush=True,
    )
    if discovery["file_count"] < 1:
        raise RuntimeError("Aucun fichier Parquet sous data/actual_load/.")
    return discovery


def run_bronze_pipeline(
    *,
    allow_download: bool = True,
    force: bool = False,
    settings: Settings | None = None,
    revision: str | None = None,
    purge_local: bool = True,
) -> dict[str, Any]:
    settings = settings or get_settings()
    if not settings.bucket_name:
        raise RuntimeError("GCP_BUCKET_NAME manquant.")
    dirs = ensure_work_dirs(settings)
    discovery = list_actual_load_files(settings=settings, revision=revision)
    sha = discovery["commit_sha"]
    snapshot = date.today().isoformat()
    processed: list[dict[str, Any]] = []

    if discovery["file_count"] < 1:
        raise RuntimeError("Aucun shard actual_load — abandon.")

    if not allow_download:
        # Reprise locale uniquement : fichiers déjà dans workdir
        local_parquets = list(dirs["raw"].rglob("*.parquet"))
        if not local_parquets:
            raise RuntimeError(
                "allow_download=false et aucun Parquet local. "
                "Relancer avec allow_download=true."
            )

    for i, meta in enumerate(discovery["files"], start=1):
        repo_path = meta["path"]
        name = meta["name"]
        print(f"[{i}/{discovery['file_count']}] {repo_path}", flush=True)
        gcs_parquet = (
            f"{settings.gcs_parquet_prefix}snapshot_date={snapshot}/"
            f"commit={sha[:12]}/{name}"
        )
        gcs_source = f"{settings.gcs_source_prefix}commit={sha[:12]}/{name}"

        # Skip GCS si déjà présent et force=false
        if not force and blob_exists(gcs_parquet, settings=settings):
            print(f"  skip GCS existant : {gcs_parquet}", flush=True)
            processed.append(
                {
                    "path": repo_path,
                    "name": name,
                    "status": "skipped_existing",
                    "gcs_uri": f"gs://{settings.bucket_name}/{gcs_parquet}",
                    "sha256": None,
                    "rows": meta.get("rows"),
                    "commit_sha": sha,
                }
            )
            continue

        if not allow_download:
            # chercher local
            candidates = list(dirs["raw"].rglob(name))
            if not candidates:
                processed.append({"path": repo_path, "name": name, "status": "rejected", "errors": ["missing_local"]})
                continue
            local_path = candidates[0]
        else:
            local_path = download_file(repo_path, dirs["raw"], settings=settings, revision=sha)

        digest = sha256_file(local_path)
        validation = validate_parquet_file(local_path)
        if not validation["ok"]:
            print(f"  REJECT : {validation['errors']}", flush=True)
            processed.append(
                {
                    "path": repo_path,
                    "name": name,
                    "status": "rejected",
                    "sha256": digest,
                    "errors": validation["errors"],
                    "warnings": validation["warnings"],
                    "rows": validation["rows"],
                }
            )
            continue

        up_src = upload_file(local_path, gcs_source, settings=settings)
        up_pq = upload_file(local_path, gcs_parquet, settings=settings)
        processed.append(
            {
                "path": repo_path,
                "name": name,
                "status": "uploaded",
                "sha256": digest,
                "rows": validation["rows"],
                "warnings": validation["warnings"],
                "units_seen": validation.get("units_seen"),
                "gcs_source": up_src.get("gs_uri"),
                "gcs_uri": up_pq.get("gs_uri"),
                "commit_sha": sha,
                "size_bytes": local_path.stat().st_size,
            }
        )
        if purge_local and local_path.exists():
            try:
                local_path.unlink()
            except OSError:
                pass

    rejected = sum(1 for f in processed if f.get("status") == "rejected")
    expected = discovery["file_count"]
    ok_n = sum(1 for f in processed if f.get("status") in {"uploaded", "skipped_existing"})
    status = "SUCCESS" if rejected == 0 and ok_n == expected and expected > 0 else "FAILED"
    manifest = build_manifest(discovery=discovery, files=processed, status=status)
    man_path = dirs["reports"] / "manifests" / f"manifest_{sha[:12]}_{snapshot}.json"
    write_manifest(manifest, man_path)
    # Copie « latest » seulement si SUCCESS
    if is_success_manifest(manifest):
        latest = dirs["reports"] / "manifests" / "manifest_latest.json"
        write_manifest(manifest, latest)
        upload_file(
            latest,
            f"{settings.gcs_manifests_prefix}manifest_latest.json",
            settings=settings,
        )
    upload_file(
        man_path,
        f"{settings.gcs_manifests_prefix}{man_path.name}",
        settings=settings,
    )
    if dirs["reports"].exists():
        upload_tree(
            dirs["reports"],
            settings.gcs_reports_prefix,
            pattern="**/*",
            settings=settings,
        )

    write_report(
        build_ingestion_report(stage="bronze_pipeline", details=manifest),
        dirs["reports"] / "report_bronze_pipeline.json",
    )
    print(
        f"Bronze terminé : status={status} validated={ok_n}/{expected} rejected={rejected}",
        flush=True,
    )
    if status != "SUCCESS":
        raise RuntimeError(
            f"Ingestion incomplète (status={status}). "
            "Manifeste non marqué SUCCESS — ne pas lancer le load BQ."
        )
    return manifest

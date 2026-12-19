"""
Pipeline Bronze ENTSO-E Actual Load.

Découverte HF → download → validate Parquet → upload GCS → manifeste.
Modes : all (tous les shards) ou sample_5 (5 fichiers, refill si déjà présents).
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from .config import Settings, get_settings
from .entsoe_validate import validate_parquet_file
from .gcs_upload import blob_exists, list_parquet_blobs_named, upload_file, upload_tree
from .hashing import sha256_file
from .huggingface_entsoe import download_file, list_actual_load_files
from .manifest import build_manifest, is_success_manifest, write_manifest
from .report import build_ingestion_report, write_report

INGEST_MODES = ("all", "sample_5")
SAMPLE_FILE_COUNT = 5


def ensure_work_dirs(settings: Settings) -> dict[str, Path]:
    raw = settings.local_raw_dir
    reports = settings.local_reports_dir
    for d in (raw, reports, reports / "manifests"):
        d.mkdir(parents=True, exist_ok=True)
    return {"raw": raw, "reports": reports}


def normalize_ingest_mode(mode: str | None) -> str:
    value = (mode or "all").strip().lower()
    if value not in INGEST_MODES:
        raise ValueError(f"ingest_mode invalide: {mode!r} (attendu: all | sample_5)")
    return value


def select_ingest_files(files: list[dict[str, Any]], ingest_mode: str) -> list[dict[str, Any]]:
    mode = normalize_ingest_mode(ingest_mode)
    ordered = list(files)
    if mode == "sample_5":
        return ordered[:SAMPLE_FILE_COUNT]
    return ordered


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
    ingest_mode: str = "all",
    settings: Settings | None = None,
    revision: str | None = None,
    purge_local: bool = True,
) -> dict[str, Any]:
    settings = settings or get_settings()
    if not settings.bucket_name:
        raise RuntimeError("GCP_BUCKET_NAME manquant.")
    mode = normalize_ingest_mode(ingest_mode)
    dirs = ensure_work_dirs(settings)
    discovery = list_actual_load_files(settings=settings, revision=revision)
    sha = discovery["commit_sha"]
    snapshot = date.today().isoformat()
    processed: list[dict[str, Any]] = []

    if discovery["file_count"] < 1:
        raise RuntimeError("Aucun shard actual_load — abandon.")

    selected = select_ingest_files(discovery["files"], mode)
    if not selected:
        raise RuntimeError("Aucun fichier sélectionné pour l'ingestion.")

    # sample_5 = refill : toujours retélécharger et réécrire les 5 shards.
    refill = mode == "sample_5"
    print(
        f"Ingestion mode={mode} fichiers={len(selected)}/{discovery['file_count']} "
        f"refill={refill}",
        flush=True,
    )

    for i, meta in enumerate(selected, start=1):
        repo_path = meta["path"]
        name = meta["name"]
        print(f"[{i}/{len(selected)}] {repo_path}", flush=True)
        default_parquet = (
            f"{settings.gcs_parquet_prefix}snapshot_date={snapshot}/"
            f"commit={sha[:12]}/{name}"
        )
        gcs_source = f"{settings.gcs_source_prefix}commit={sha[:12]}/{name}"
        existing = list_parquet_blobs_named(name, settings=settings)
        gcs_parquet = existing[0] if existing else default_parquet

        if not refill and (existing or blob_exists(default_parquet, settings=settings)):
            skip_uri = existing[0] if existing else default_parquet
            print(f"  skip GCS existant : {skip_uri}", flush=True)
            processed.append(
                {
                    "path": repo_path,
                    "name": name,
                    "status": "skipped_existing",
                    "gcs_uri": f"gs://{settings.bucket_name}/{skip_uri}",
                    "sha256": None,
                    "rows": meta.get("rows"),
                    "commit_sha": sha,
                }
            )
            continue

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

        targets = existing if (refill and existing) else [gcs_parquet]
        up_src = upload_file(
            local_path, gcs_source, settings=settings, skip_if_same_size=not refill
        )
        last_up: dict[str, Any] | None = None
        for target in targets:
            last_up = upload_file(
                local_path,
                target,
                settings=settings,
                skip_if_same_size=not refill,
            )
            print(f"  {'refill' if refill else 'upload'} : {target}", flush=True)

        processed.append(
            {
                "path": repo_path,
                "name": name,
                "status": "refilled" if refill else "uploaded",
                "sha256": digest,
                "rows": validation["rows"],
                "warnings": validation["warnings"],
                "units_seen": validation.get("units_seen"),
                "gcs_source": up_src.get("gs_uri"),
                "gcs_uri": (last_up or {}).get("gs_uri"),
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
    expected = len(selected)
    ok_n = sum(
        1
        for f in processed
        if f.get("status") in {"uploaded", "skipped_existing", "refilled"}
    )
    status = "SUCCESS" if rejected == 0 and ok_n == expected and expected > 0 else "FAILED"
    manifest = build_manifest(
        discovery=discovery,
        files=processed,
        status=status,
        ingest_mode=mode,
        expected_file_count=expected,
    )
    man_path = dirs["reports"] / "manifests" / f"manifest_{sha[:12]}_{snapshot}_{mode}.json"
    write_manifest(manifest, man_path)
    if is_success_manifest(manifest):
        latest = dirs["reports"] / "manifests" / "manifest_latest.json"
        write_manifest(manifest, latest)
        upload_file(
            latest,
            f"{settings.gcs_manifests_prefix}manifest_latest.json",
            settings=settings,
            skip_if_same_size=False,
        )
    upload_file(
        man_path,
        f"{settings.gcs_manifests_prefix}{man_path.name}",
        settings=settings,
        skip_if_same_size=False,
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
        f"Bronze terminé : mode={mode} status={status} validated={ok_n}/{expected} rejected={rejected}",
        flush=True,
    )
    if status != "SUCCESS":
        raise RuntimeError(
            f"Ingestion incomplète (status={status}). "
            "Manifeste non marqué SUCCESS — ne pas lancer le load BQ."
        )
    return manifest

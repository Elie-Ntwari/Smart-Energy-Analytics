"""Manifestes d'ingestion ENTSO-E — SUCCESS si le périmètre demandé est complet."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def build_manifest(
    *,
    discovery: dict[str, Any],
    files: list[dict[str, Any]],
    status: str,
    schema_version: str = "entsoe_actual_load_v1",
    ingest_mode: str = "all",
    expected_file_count: int | None = None,
) -> dict[str, Any]:
    ok_files = [f for f in files if f.get("status") in {"uploaded", "skipped_existing", "validated", "refilled"}]
    rejected = [f for f in files if f.get("status") == "rejected"]
    total_rows = sum(int(f.get("rows") or 0) for f in ok_files)
    expected = (
        int(expected_file_count)
        if expected_file_count is not None
        else int(discovery.get("file_count") or 0)
    )
    return {
        "schema_version": schema_version,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "repo_id": discovery.get("repo_id"),
        "config": discovery.get("config"),
        "commit_sha": discovery.get("commit_sha"),
        "revision_requested": discovery.get("revision_requested"),
        "ingest_mode": ingest_mode,
        "source_file_count": discovery.get("file_count"),
        "expected_file_count": expected,
        "processed_file_count": len(files),
        "validated_file_count": len(ok_files),
        "rejected_file_count": len(rejected),
        "total_rows": total_rows,
        "status": status,
        "files": files,
        "disclaimer": (
            "ENTSO-E Actual Load via Hugging Face. "
            "Historical European electricity load (MW). "
            "License: check ENTSO-E / dataset card (license: other)."
        ),
    }


def write_manifest(payload: dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    return path


def is_success_manifest(payload: dict[str, Any]) -> bool:
    if payload.get("status") != "SUCCESS":
        return False
    expected = int(payload.get("expected_file_count") or 0)
    validated = int(payload.get("validated_file_count") or 0)
    rejected = int(payload.get("rejected_file_count") or 0)
    return expected > 0 and validated == expected and rejected == 0

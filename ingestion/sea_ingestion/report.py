"""Rapports d'ingestion JSON (provenance, volumétrie, statut)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def build_ingestion_report(
    *,
    stage: str,
    details: dict[str, Any],
    status: str = "success",
) -> dict[str, Any]:
    return {
        "stage": stage,
        "status": status,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "disclaimer": (
            "ENTSO-E Actual Load (Hugging Face hsilvosa/entsoe-day-ahead). "
            "Historical European electricity load analyses — not DRC grid measurements. "
            "License: other — verify ENTSO-E terms."
        ),
        "details": details,
    }


def write_report(report: dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return path

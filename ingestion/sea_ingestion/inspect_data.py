"""
Inspection HEEW sans charger 12M de lignes en mémoire.

Lit les en-têtes, échantillonne, estime les lignes, classe la hiérarchie.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from .config import EXPECTED_ENERGY_COLUMNS, Settings, get_settings
from .hashing import sha256_file
from .hierarchy import classify_filename


def _count_lines(path: Path, max_bytes: int | None = None) -> int:
    """Compte les lignes (approx. nombre d'enregistrements = lines - 1)."""
    n = 0
    read = 0
    with path.open("rb") as fh:
        for line in fh:
            n += 1
            read += len(line)
            if max_bytes is not None and read >= max_bytes:
                break
    return n


def inspect_file(path: Path, sample_rows: int = 5) -> dict[str, Any]:
    clf = classify_filename(path)
    size = path.stat().st_size
    digest = sha256_file(path)
    try:
        sample = pd.read_csv(path, nrows=sample_rows)
        columns = list(sample.columns)
        dtypes = {c: str(sample[c].dtype) for c in columns}
        null_rates = {
            c: float(sample[c].isna().mean()) for c in columns
        }
        # Période approximative depuis l'échantillon + scan Year min/max si présent
        year_min = year_max = None
        if "Year" in columns:
            # lecture chunkée légère pour min/max Year
            ymin, ymax = None, None
            for chunk in pd.read_csv(path, usecols=["Year"], chunksize=100_000):
                cmin = int(chunk["Year"].min())
                cmax = int(chunk["Year"].max())
                ymin = cmin if ymin is None else min(ymin, cmin)
                ymax = cmax if ymax is None else max(ymax, cmax)
            year_min, year_max = ymin, ymax
        line_count = _count_lines(path)
        approx_rows = max(line_count - 1, 0)
        missing_expected = [c for c in EXPECTED_ENERGY_COLUMNS if c not in columns] if clf.kind == "energy" else []
        extra = [c for c in columns if c not in EXPECTED_ENERGY_COLUMNS] if clf.kind == "energy" else columns
        return {
            "file": path.name,
            "path": str(path),
            "level": clf.level,
            "entity_id": clf.entity_id,
            "kind": clf.kind,
            "size_bytes": size,
            "sha256": digest,
            "approx_rows": approx_rows,
            "columns": columns,
            "dtypes_sample": dtypes,
            "null_rates_sample": null_rates,
            "year_min": year_min,
            "year_max": year_max,
            "missing_expected_energy_columns": missing_expected,
            "other_or_weather_columns": extra if clf.kind != "energy" else [
                c for c in columns if c not in EXPECTED_ENERGY_COLUMNS
            ],
            "status": "ok",
        }
    except Exception as exc:  # noqa: BLE001 — rapport d'inspection
        return {
            "file": path.name,
            "path": str(path),
            "level": clf.level,
            "entity_id": clf.entity_id,
            "kind": clf.kind,
            "size_bytes": size,
            "sha256": digest,
            "status": "error",
            "error": type(exc).__name__,
        }


def inventaire(
    raw_dir: Path | None = None,
    *,
    settings: Settings | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    settings = settings or get_settings()
    raw_dir = Path(raw_dir) if raw_dir else settings.local_raw_dir
    files = sorted(raw_dir.glob("*.csv"))
    if limit is not None:
        files = files[:limit]

    reports = [inspect_file(p) for p in files]
    levels = Counter(r.get("level") for r in reports)
    kinds = Counter(r.get("kind") for r in reports)

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_dir": str(raw_dir),
        "file_count": len(reports),
        "levels": dict(levels),
        "kinds": dict(kinds),
        "scientific_notes": {
            "hierarchy": "Ne pas additionner building + community + region",
            "geography": "ASU / USA — pas RDC / SNEL",
            "emissions": "Emission = estimation GES, pas mesure directe bâtiment",
            "columns_source": "Dong et al. 2025 Table 2 — confirmer en-têtes réels",
        },
        "files": reports,
    }
    return payload


def write_inventory(payload: dict[str, Any], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_path

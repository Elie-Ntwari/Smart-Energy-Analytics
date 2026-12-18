"""Contrôles de qualité sur fichiers et DataFrames HEEW."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from .config import EXPECTED_ENERGY_COLUMNS
from .hierarchy import classify_filename


def validate_energy_columns(columns: list[str]) -> dict[str, Any]:
    missing = [c for c in EXPECTED_ENERGY_COLUMNS if c not in columns]
    unexpected = [c for c in columns if c not in EXPECTED_ENERGY_COLUMNS]
    return {
        "ok": len(missing) == 0,
        "missing": missing,
        "unexpected": unexpected,
        "note": (
            "Les colonnes attendues viennent de Dong et al. 2025 Table 2. "
            "unexpected n'est pas forcément une erreur (variantes d'en-têtes)."
        ),
    }


def validate_time_parts(df: pd.DataFrame) -> dict[str, Any]:
    issues: list[str] = []
    for col, low, high in [
        ("Year", 2014, 2022),
        ("Month", 1, 12),
        ("Day", 1, 31),
        ("Hour", 0, 23),
    ]:
        if col not in df.columns:
            issues.append(f"missing_column:{col}")
            continue
        s = pd.to_numeric(df[col], errors="coerce")
        if s.isna().any():
            issues.append(f"non_numeric_or_null:{col}")
        if ((s < low) | (s > high)).any():
            issues.append(f"out_of_range:{col}")
    return {"ok": len(issues) == 0, "issues": issues}


def detect_duplicate_keys(df: pd.DataFrame, key_cols: list[str] | None = None) -> dict[str, Any]:
    key_cols = key_cols or ["Year", "Month", "Day", "Hour"]
    present = [c for c in key_cols if c in df.columns]
    if len(present) != len(key_cols):
        return {"ok": False, "duplicate_rows": None, "error": "key_columns_incomplete"}
    dup = int(df.duplicated(subset=present).sum())
    return {"ok": dup == 0, "duplicate_rows": dup, "key_cols": present}


def validate_csv_file(path: Path, sample_rows: int = 50_000) -> dict[str, Any]:
    clf = classify_filename(path)
    df = pd.read_csv(path, nrows=sample_rows)
    col_check = validate_energy_columns(list(df.columns)) if clf.kind == "energy" else {"ok": True, "note": "weather_or_other"}
    time_check = validate_time_parts(df)
    dup_check = detect_duplicate_keys(df)
    return {
        "file": path.name,
        "level": clf.level,
        "entity_id": clf.entity_id,
        "kind": clf.kind,
        "rows_sampled": len(df),
        "columns": col_check,
        "time": time_check,
        "duplicates": dup_check,
        "ok": bool(col_check.get("ok", True) and time_check["ok"] and dup_check["ok"]),
    }

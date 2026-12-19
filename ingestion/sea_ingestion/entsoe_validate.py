"""Validation Parquet ENTSO-E Actual Load (PyArrow)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pyarrow.parquet as pq

from .config import ALLOWED_RESOLUTIONS, REQUIRED_COLUMNS


def validate_parquet_file(path: Path, *, max_rows_scan: int | None = 500_000) -> dict[str, Any]:
    """
    Contrôles minimaux sur un shard.
    Ne remplace pas les nulls ; rapporte les anomalies.
    """
    errors: list[str] = []
    warnings: list[str] = []
    try:
        pf = pq.ParquetFile(path)
    except Exception as exc:
        return {
            "path": str(path),
            "ok": False,
            "errors": [f"parquet_unreadable: {exc}"],
            "warnings": [],
            "rows": 0,
            "columns": [],
        }

    schema_names = [f.name for f in pf.schema_arrow]
    missing = [c for c in REQUIRED_COLUMNS if c not in schema_names]
    if missing:
        errors.append(f"missing_columns: {missing}")

    rows = pf.metadata.num_rows if pf.metadata else 0
    neg_load = 0
    null_load = 0
    bad_resolution = 0
    units: set[str] = set()

    scanned = 0
    if "load" in schema_names or "resolution" in schema_names:
        for batch in pf.iter_batches(batch_size=65_536, columns=[c for c in ("load", "resolution", "unit") if c in schema_names]):
            scanned += batch.num_rows
            if "load" in batch.column_names:
                col = batch.column("load")
                null_load += col.null_count
                # valeurs négatives
                try:
                    import pyarrow.compute as pc

                    neg_load += int(pc.sum(pc.less(col, 0)).as_py() or 0)
                except Exception:
                    pass
            if "resolution" in batch.column_names:
                import pyarrow.compute as pc

                for v in batch.column("resolution").to_pylist():
                    if v is not None and str(v) not in ALLOWED_RESOLUTIONS:
                        bad_resolution += 1
            if "unit" in batch.column_names:
                for v in batch.column("unit").to_pylist():
                    if v is not None:
                        units.add(str(v))
            if max_rows_scan is not None and scanned >= max_rows_scan:
                warnings.append(f"scan_truncated_at_{scanned}")
                break

    if neg_load:
        errors.append(f"negative_load_count={neg_load}")
    if bad_resolution:
        warnings.append(f"unexpected_resolution_count={bad_resolution}")
    if null_load:
        warnings.append(f"null_load_count={null_load}")

    return {
        "path": str(path),
        "name": path.name,
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "rows": rows,
        "columns": schema_names,
        "units_seen": sorted(units),
        "rows_scanned": scanned,
    }

"""
Conversion CSV → Parquet (chunkée) pour Bronze.

Préserve les CSV sources. Les Parquet sont compressés (snappy) et regroupés
par entité (un fichier parquet par CSV source) pour éviter des milliers de
petits fichiers.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from .hashing import sha256_file
from .hierarchy import classify_filename


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Renommage technique stable pour Parquet/BQ (espaces → underscore)."""
    mapping = {c: c.strip().replace(" ", "_").replace("/", "_") for c in df.columns}
    out = df.rename(columns=mapping)
    return out


def csv_to_parquet(
    csv_path: Path,
    parquet_path: Path,
    *,
    chunksize: int = 200_000,
    compression: str = "snappy",
) -> dict[str, Any]:
    clf = classify_filename(csv_path)
    parquet_path.parent.mkdir(parents=True, exist_ok=True)

    writer: pq.ParquetWriter | None = None
    rows = 0
    rejected = 0

    try:
        for chunk in pd.read_csv(csv_path, chunksize=chunksize):
            before = len(chunk)
            # Rejet minimal : lignes sans Year/Month/Day/Hour si présentes
            needed = [c for c in ("Year", "Month", "Day", "Hour") if c in chunk.columns]
            if needed:
                valid = chunk.dropna(subset=needed)
                rejected += before - len(valid)
                chunk = valid
            chunk = _normalize_columns(chunk)
            chunk["source_file"] = csv_path.name
            chunk["hierarchy_level"] = clf.level
            chunk["entity_id"] = clf.entity_id
            chunk["ingested_at_utc"] = datetime.now(timezone.utc).isoformat()

            table = pa.Table.from_pandas(chunk, preserve_index=False)
            if writer is None:
                writer = pq.ParquetWriter(parquet_path, table.schema, compression=compression)
            writer.write_table(table)
            rows += len(chunk)
    finally:
        if writer is not None:
            writer.close()

    digest = sha256_file(parquet_path) if parquet_path.exists() else None
    return {
        "source_csv": csv_path.name,
        "parquet": str(parquet_path),
        "level": clf.level,
        "entity_id": clf.entity_id,
        "rows_written": rows,
        "rows_rejected": rejected,
        "sha256": digest,
        "size_bytes": parquet_path.stat().st_size if parquet_path.exists() else 0,
    }


def convert_directory(
    raw_dir: Path,
    out_dir: Path,
    *,
    level_filter: str | None = None,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    files = sorted(raw_dir.glob("*.csv"))
    results: list[dict[str, Any]] = []
    for path in files:
        clf = classify_filename(path)
        if level_filter and clf.level != level_filter:
            continue
        sub = out_dir / clf.level
        out = sub / f"{path.stem}.parquet"
        # Idempotence : si parquet existe et plus récent que CSV, skip
        if out.exists() and out.stat().st_mtime >= path.stat().st_mtime:
            results.append(
                {
                    "source_csv": path.name,
                    "parquet": str(out),
                    "status": "skipped_existing",
                    "level": clf.level,
                    "entity_id": clf.entity_id,
                    "sha256": sha256_file(out),
                    "size_bytes": out.stat().st_size,
                }
            )
        else:
            info = csv_to_parquet(path, out)
            info["status"] = "converted"
            results.append(info)
        if limit is not None and len(results) >= limit:
            break
    return results

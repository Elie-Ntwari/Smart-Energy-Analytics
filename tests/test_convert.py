"""Tests conversion CSV → Parquet sur mini jeu synthétique."""

from pathlib import Path

import pandas as pd

from sea_ingestion.convert import csv_to_parquet
from sea_ingestion.hashing import sha256_file


def test_csv_to_parquet_roundtrip(tmp_path: Path):
    csv_path = tmp_path / "BN001_energy.csv"
    df = pd.DataFrame(
        {
            "Year": [2020, 2020],
            "Month": [1, 1],
            "Day": [1, 1],
            "Hour": [0, 1],
            "Weekday": [3, 3],
            "Electricity": [10.5, 11.0],
            "PV": [0.0, 0.1],
            "Cooling": [1.0, 1.1],
            "Heat": [0.2, 0.2],
            "Total Energy": [0.5, 0.6],
            "Emission": [0.01, 0.02],
        }
    )
    df.to_csv(csv_path, index=False)
    out = tmp_path / "BN001_energy.parquet"
    info = csv_to_parquet(csv_path, out, chunksize=1)
    assert out.exists()
    assert info["rows_written"] == 2
    assert info["entity_id"] == "BN001"
    assert sha256_file(out)
    loaded = pd.read_parquet(out)
    assert "Electricity" in loaded.columns or "electricity" in [c.lower() for c in loaded.columns]
    assert "hierarchy_level" in loaded.columns
    assert loaded["hierarchy_level"].iloc[0] == "building"


def test_idempotent_hash_stable(tmp_path: Path):
    p = tmp_path / "x.bin"
    p.write_bytes(b"abc")
    assert sha256_file(p) == sha256_file(p)

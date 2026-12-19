"""Tests validation Parquet ENTSO-E (mini fichier synthétique)."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from sea_ingestion.entsoe_pipeline import select_ingest_files
from sea_ingestion.entsoe_validate import validate_parquet_file
from sea_ingestion.manifest import build_manifest, is_success_manifest


def _write_sample(path: Path, *, neg: bool = False) -> None:
    load = [-1.0, 10.0] if neg else [100.0, 200.0]
    ts = [
        dt.datetime(2015, 1, 1, tzinfo=dt.timezone.utc),
        dt.datetime(2015, 1, 1, 0, 15, tzinfo=dt.timezone.utc),
    ]
    table = pa.table(
        {
            "record_id": ["a" * 64, "b" * 64],
            "timestamp_utc": pa.array(ts, type=pa.timestamp("us", tz="UTC")),
            "zone_key": ["AL", "AL"],
            "country_code": ["AL", "AL"],
            "load": load,
            "resolution": ["PT15M", "PT15M"],
            "unit": ["MAW", "MAW"],
        }
    )
    pq.write_table(table, path)


def test_validate_ok(tmp_path: Path):
    p = tmp_path / "part.parquet"
    _write_sample(p)
    r = validate_parquet_file(p)
    assert r["ok"] is True
    assert r["rows"] == 2


def test_validate_negative_load(tmp_path: Path):
    p = tmp_path / "bad.parquet"
    _write_sample(p, neg=True)
    r = validate_parquet_file(p)
    assert r["ok"] is False
    assert any("negative_load" in e for e in r["errors"])


def test_manifest_success_gate():
    discovery = {
        "repo_id": "x",
        "config": "actual_load",
        "commit_sha": "abc",
        "file_count": 2,
    }
    files = [
        {"status": "uploaded", "rows": 10},
        {"status": "skipped_existing", "rows": 20},
    ]
    m = build_manifest(discovery=discovery, files=files, status="SUCCESS")
    assert is_success_manifest(m)
    m2 = build_manifest(
        discovery=discovery,
        files=files + [{"status": "rejected"}],
        status="FAILED",
    )
    assert not is_success_manifest(m2)


def test_select_ingest_files_sample_and_all():
    files = [{"name": f"f{i}.parquet"} for i in range(8)]
    assert len(select_ingest_files(files, "all")) == 8
    sample = select_ingest_files(files, "sample_5")
    assert [f["name"] for f in sample] == [f"f{i}.parquet" for i in range(5)]


def test_manifest_sample_success_gate():
    discovery = {
        "repo_id": "x",
        "config": "actual_load",
        "commit_sha": "abc",
        "file_count": 16,
    }
    files = [{"status": "refilled", "rows": 10} for _ in range(5)]
    m = build_manifest(
        discovery=discovery,
        files=files,
        status="SUCCESS",
        ingest_mode="sample_5",
        expected_file_count=5,
    )
    assert is_success_manifest(m)
    assert m["ingest_mode"] == "sample_5"
    assert m["source_file_count"] == 16

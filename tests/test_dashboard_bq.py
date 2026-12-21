"""Couche d'accès BigQuery du dashboard — sans connexion GCP."""

import ast
import sys
from pathlib import Path

import pytest

DASH = Path(__file__).resolve().parents[1] / "dashboard"
if str(DASH) not in sys.path:
    sys.path.insert(0, str(DASH))

from lib import bq


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("GCP_PROJECT_ID", "demo-project")
    monkeypatch.setenv("BQ_GOLD_DATASET", "sea_gold")
    monkeypatch.delenv("STREAMLIT_BQ_DATASET", raising=False)


def test_app_imports_exist_in_lib():
    """Chaque nom importé par app.py depuis lib.bq doit exister."""
    tree = ast.parse((DASH / "app.py").read_text(encoding="utf-8"))
    imported = [
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module == "lib.bq"
        for alias in node.names
    ]
    assert imported, "app.py n'importe plus lib.bq"
    for name in imported:
        assert hasattr(bq, name), f"lib.bq.{name} manquant"


def test_table_ref_uses_gold_dataset():
    assert bq.table_ref("fact_electricity_load") == "`demo-project.sea_gold.fact_electricity_load`"


def test_table_ref_requires_project(monkeypatch):
    monkeypatch.delenv("GCP_PROJECT_ID")
    with pytest.raises(bq.BigQueryUnavailableError):
        bq.table_ref("fact_electricity_load")


def test_timeseries_query_prunes_partitions_and_uses_params():
    sql = bq.build_timeseries_query("PT60M")
    assert "observation_date >= date(@start_ts)" in sql
    assert "zone_key = @zone" in sql
    assert "resolution = @resolution" in sql
    assert "PT60M" not in sql  # valeur passée en paramètre, pas en dur


def test_timeseries_query_without_resolution():
    assert "@resolution" not in bq.build_timeseries_query(None)


def test_ranking_query_prunes_partitions():
    sql = bq.build_zone_ranking_query()
    assert "observation_date >= date(@start_ts)" in sql
    assert "group by zone_key" in sql


def test_zones_query_country_filter():
    assert "@country" in bq.build_zones_query("FR")
    assert "@country" not in bq.build_zones_query(None)


def test_invalid_resolution_rejected():
    with pytest.raises(ValueError):
        bq._validate_resolution("PT5M")


def test_probe_gold_reports_unavailable(monkeypatch):
    def boom():
        raise bq.BigQueryUnavailableError("pas de credentials")

    monkeypatch.setattr(bq, "_client", boom)
    status = bq.probe_gold()
    assert status["ok"] is False
    assert status["reason"] == "unavailable"

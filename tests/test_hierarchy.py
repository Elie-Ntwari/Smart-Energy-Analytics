"""Tests des règles hiérarchiques HEEW."""

from pathlib import Path

import pytest

from sea_ingestion.hierarchy import assert_no_cross_level_sum, classify_filename


def test_classify_building():
    c = classify_filename("BN075_energy.csv")
    assert c.level == "building"
    assert c.entity_id == "BN075"
    assert c.kind == "energy"


def test_classify_community():
    c = classify_filename("CN03_energy.csv")
    assert c.level == "community"
    assert c.entity_id == "CN03"


def test_classify_region_and_weather():
    assert classify_filename("Total_energy.csv").level == "region"
    assert classify_filename("Total_weather.csv").level == "weather"


def test_no_cross_level_sum_rejects_mix():
    with pytest.raises(ValueError):
        assert_no_cross_level_sum({"building", "community"})


def test_single_level_ok():
    assert_no_cross_level_sum({"building"})


def test_path_object():
    c = classify_filename(Path("data/raw/BN001_energy.csv"))
    assert c.entity_id == "BN001"

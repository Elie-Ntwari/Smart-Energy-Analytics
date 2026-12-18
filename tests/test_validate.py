"""Tests validation schémas / dates / doublons (données synthétiques)."""

import pandas as pd

from sea_ingestion.validate import (
    detect_duplicate_keys,
    validate_energy_columns,
    validate_time_parts,
)


def test_energy_columns_complete():
    cols = [
        "Year",
        "Month",
        "Day",
        "Hour",
        "Weekday",
        "Electricity",
        "PV",
        "Cooling",
        "Heat",
        "Total Energy",
        "Emission",
    ]
    result = validate_energy_columns(cols)
    assert result["ok"] is True
    assert result["missing"] == []


def test_energy_columns_missing():
    result = validate_energy_columns(["Year", "Electricity"])
    assert result["ok"] is False
    assert "Month" in result["missing"]


def test_time_parts_ok():
    df = pd.DataFrame(
        {
            "Year": [2018, 2019],
            "Month": [1, 12],
            "Day": [1, 31],
            "Hour": [0, 23],
        }
    )
    assert validate_time_parts(df)["ok"] is True


def test_time_parts_out_of_range():
    df = pd.DataFrame({"Year": [2010], "Month": [1], "Day": [1], "Hour": [0]})
    assert validate_time_parts(df)["ok"] is False


def test_duplicates_detected():
    df = pd.DataFrame(
        {
            "Year": [2020, 2020],
            "Month": [1, 1],
            "Day": [1, 1],
            "Hour": [0, 0],
        }
    )
    result = detect_duplicate_keys(df)
    assert result["ok"] is False
    assert result["duplicate_rows"] == 1

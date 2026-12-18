"""Prévision : split temporel + MAE — données synthétiques."""

import sys
from pathlib import Path

import pandas as pd

DASH = Path(__file__).resolve().parents[1] / "dashboard"
if str(DASH) not in sys.path:
    sys.path.insert(0, str(DASH))

from lib.forecast import short_term_forecast  # noqa: E402


def test_forecast_returns_mae():
    idx = pd.date_range("2020-01-01", periods=120, freq="h")
    df = pd.DataFrame(
        {
            "ts_hour": idx,
            "electricity_kw": [10 + (i % 24) * 0.3 for i in range(120)],
        }
    )
    result = short_term_forecast(df)
    assert result is not None
    assert "mae" in result
    assert result["mae"] >= 0
    assert len(result["forecast"]) == 24


def test_forecast_too_short():
    df = pd.DataFrame({"ts_hour": pd.date_range("2020-01-01", periods=10, freq="h"), "electricity_kw": range(10)})
    assert short_term_forecast(df) is None

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
import scoring


@pytest.fixture(scope="module")
def df():
    return scoring.score(scoring.load_financials()).set_index(["company", "fiscal_year"])


def test_known_scores(df):
    assert df.loc[("MTN", 2016), "total_risk_score"] == 4
    assert df.loc[("Telkom", 2023), "total_risk_score"] == 5


def test_loss_counts_even_without_revenue(df):
    row = df.loc[("Cell C", 2023)]
    assert row["profit_risk"] == 2
    assert row["risk_category"] == "Insufficient data"


def test_no_data_is_not_low_risk(df):
    assert df.loc[("Cell C", 2018), "risk_category"] == "Insufficient data"


def test_pbt_excluded(df):
    assert df.loc[("Cell C", 2024), "net_profit_loss_zar_m"] != df.loc[("Cell C", 2024), "net_profit_loss_zar_m"]


@pytest.mark.parametrize("points,expected", [(1, "Low Risk"), (2, "Medium Risk"), (3, "Medium Risk"), (4, "High Risk")])
def test_category_boundaries(points, expected):
    assert scoring.category(points) == expected


@pytest.mark.parametrize("text,value", [("(829)", -829), ("1,234", 1234)])
def test_accounting_numbers(text, value):
    assert scoring.to_number(text) == value

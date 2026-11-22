"""Check the headline figures quoted in the README against the exported data."""
from pathlib import Path

import pandas as pd
import pytest

DATA = Path(__file__).resolve().parents[1] / "tableau" / "tableau_export.csv"


@pytest.fixture(scope="module")
def orders():
    df = pd.read_csv(DATA, encoding="utf-8", encoding_errors="ignore")
    df["late"] = pd.to_numeric(df["late_delivery_risk"], errors="coerce")
    return df


def test_row_count(orders):
    assert len(orders) == 180_519


def test_overall_late_rate(orders):
    assert orders["late"].mean() * 100 == pytest.approx(54.8, abs=0.1)


def test_first_class_late_rate(orders):
    first_class = orders[orders["shipping_mode"] == "First Class"]
    assert first_class["late"].mean() * 100 == pytest.approx(95.3, abs=0.2)


def test_late_rate_is_similar_across_categories(orders):
    by_category = orders.groupby("category_name")["late"].agg(["mean", "size"])
    big = by_category[by_category["size"] > 500]["mean"] * 100
    assert len(big) == 23
    assert big.min() > 50 and big.max() < 60

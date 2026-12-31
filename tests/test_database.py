"""The rules that turn raw SEC values into one value per company, metric and year."""

from __future__ import annotations

import csv

import pytest

from analyst import db
from analyst.config import PROJECT_ROOT, load_config
from analyst.tools import METRICS


def fact(config: dict, ticker: str, metric: str, year: int) -> dict:
    rows = db.query(config["paths"]["duckdb"], "select * from fct_annual_metrics "
                    "where ticker = ? and metric = ? and fiscal_year = ?", [ticker, metric, year])
    assert len(rows) == 1, f"expected exactly one value, found {len(rows)}"
    return rows[0]


def test_restated_value_latest_wins_and_first_is_kept(config):
    row = fact(config, "TST", "revenue", 2024)
    assert row["value"] == 1_250_000_000
    assert row["first_reported_value"] == 1_200_000_000
    assert row["is_restated"]
    assert str(row["filed_date"]) == "2025-03-15"  # the source is the later report


def test_later_rounding_is_not_a_restatement(config):
    row = fact(config, "TST", "net_income", 2023)
    assert row["value"] == -50_000_000
    assert not row["is_restated"]


def test_tag_with_the_better_priority_wins(config):
    row = fact(config, "TST", "revenue", 2023)
    assert row["value"] == 1_000_000_000  # not the 9,999 million under us-gaap:Revenues
    assert row["source_tag"] == "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"


def test_quarter_is_not_taken_for_the_year(config):
    assert fact(config, "TST", "revenue", 2025)["value"] == 1_500_000_000


def test_only_the_reporting_currency_is_kept(config):
    row = fact(config, "EUX", "revenue", 2025)
    assert (row["value"], row["unit"]) == (660_000_000, "EUR")


def test_fiscal_year_is_the_year_it_ends_in(config):
    row = fact(config, "TST", "revenue", 2025)  # the SEC label on this value says 2024
    assert str(row["fiscal_year_end"]) == "2025-01-31"


def test_only_the_newest_five_years_are_kept(config):
    rows = db.query(config["paths"]["duckdb"],
                    "select distinct fiscal_year from fct_annual_metrics order by fiscal_year")
    assert [r["fiscal_year"] for r in rows] == [2021, 2022, 2023, 2024, 2025]


def test_company_facts_are_read_from_the_data(config):
    rows = db.query(config["paths"]["duckdb"], "select * from dim_company order by ticker")
    assert [(r["ticker"], r["form_type"], r["accounting_standard"], r["currency"], r["fiscal_year_end_month"])
            for r in rows] == [("EUX", "20-F", "IFRS", "EUR", 12), ("TST", "10-K", "US GAAP", "USD", 1)]


def test_the_assistant_cannot_change_the_database(config):
    with pytest.raises(Exception, match="read-only"):
        db.query(config["paths"]["duckdb"], "delete from fct_annual_metrics")


def test_metric_map_matches_the_settings_and_tools():
    """A metric added in one place only would silently be missing in another."""
    with (PROJECT_ROOT / "dbt_project" / "seeds" / "metric_map.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert {r["metric"] for r in rows} == set(load_config()["metrics"]) == set(METRICS)
    assert {r["period_type"] for r in rows} <= {"duration", "instant"}
    assert {r["value_kind"] for r in rows} <= {"money", "count"}
    keys = [(r["metric"], r["taxonomy"], r["priority"]) for r in rows]
    assert len(keys) == len(set(keys)), "two tags of a metric share a priority, so neither clearly wins"

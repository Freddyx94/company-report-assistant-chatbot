"""The tools the model can call: exact values with unit and source, and clear "not available" answers."""

from __future__ import annotations

import json

import pytest

from analyst.tools import TOOLS, run_tool, tool_definitions


def call(name, args, config, registry):
    text, is_error = run_tool(name, args, config, registry)
    return json.loads(text), is_error


@pytest.mark.parametrize("name", ["Testcorp", "tst", "TESTCORP INC.", "Testcorp's"])
def test_find_company_by_name_or_ticker(name, config, registry):
    result, is_error = call("find_company", {"query": name}, config, registry)
    assert not is_error
    assert (result["ticker"], result["currency"], result["accounting_standard"]) == ("TST", "USD", "US GAAP")
    assert result["fiscal_years_available"] == "2021 to 2025"


def test_company_not_covered_lists_the_ones_that_are(config, registry):
    result, is_error = call("get_metric", {"company": "Google", "metric": "revenue", "fiscal_year": 2024}, config, registry)
    assert is_error
    assert "not a company in scope" in result["error"] and "Testcorp (TST)" in result["error"]


def test_get_metric_has_unit_standard_year_end_and_source(config, registry):
    result, _ = call("get_metric", {"company": "Eurosoft", "metric": "revenue", "fiscal_year": 2024}, config, registry)
    assert (result["value"], result["unit"], result["display"]) == (600, "EUR million", "EUR 600 million")
    assert (result["accounting_standard"], result["fiscal_year_end"]) == ("IFRS", "2024-12-31")
    assert result["source_id"] == "D1"
    assert registry.sources["D1"].url == result["filing_url"]
    assert result["filing_url"].startswith("https://www.sec.gov/Archives/edgar/data/2002/")


def test_restated_value_says_so(config, registry):
    result, _ = call("get_metric", {"company": "TST", "metric": "revenue", "fiscal_year": 2024}, config, registry)
    assert result["display"] == "USD 1,250 million"
    assert "First reported as USD 1,200 million" in result["restated"]


def test_year_not_in_the_data(config, registry):
    result, is_error = call("get_metric", {"company": "TST", "metric": "revenue", "fiscal_year": 2019}, config, registry)
    assert not is_error and result["found"] is False
    assert "Available fiscal years: 2021, 2022, 2023, 2024, 2025" in result["message"]
    assert not registry.sources  # nothing found, so nothing to cite


def test_metric_the_company_does_not_report(config, registry):
    result, _ = call("get_metric", {"company": "TST", "metric": "gross_profit", "fiscal_year": 2024}, config, registry)
    assert result["found"] is False and "does not report gross_profit" in result["message"]
    result, _ = call("get_metric", {"company": "TST", "metric": "employees", "fiscal_year": 2024}, config, registry)
    assert "search_reports" in result["message"]  # tells the model where else to look


def test_compare_warns_about_currency_standard_and_year_end(config, registry):
    result, _ = call("compare_metric", {"companies": ["TST", "EUX"], "metric": "revenue", "fiscal_years": [2025]},
                     config, registry)
    assert [(r["ticker"], r["display"]) for r in result["rows"]] == [("TST", "USD 1,500 million"), ("EUX", "EUR 660 million")]
    notes = " ".join(result["notes"])
    for warning in ("different currencies", "different accounting standards", "different months"):
        assert warning in notes


def test_compare_one_company_has_no_warnings_and_lists_gaps(config, registry):
    result, _ = call("compare_metric", {"companies": ["TST", "Testcorp"], "metric": "revenue", "fiscal_years": [2025, 2030]},
                     config, registry)
    assert len(result["rows"]) == 1 and result["notes"] == []
    assert "2030 is not in the database" in result["missing"][0]


def test_search_finds_the_passage_in_the_newest_report(config, registry):
    result, _ = call("search_reports", {"query": "artificial intelligence regulation", "company": "Testcorp",
                                        "fiscal_year": None}, config, registry)
    assert "artificial intelligence" in result["results"][0]["text"]
    assert {r["fiscal_year"] for r in result["results"]} == {2025}
    assert {r["company"] for r in result["results"]} == {"Testcorp"}


def test_search_respects_the_year_and_says_when_there_is_no_report(config, registry):
    result, _ = call("search_reports", {"query": "engineers", "company": "TST", "fiscal_year": 2024}, config, registry)
    assert [r["fiscal_year"] for r in result["results"]] == [2024]
    result, _ = call("search_reports", {"query": "engineers", "company": "TST", "fiscal_year": 2019}, config, registry)
    assert result["results"] == [] and "2024, 2025" in result["message"]


@pytest.mark.parametrize("name, args", [
    ("calculate", {"expression": "1 / 0", "label": "x"}),
    ("get_metric", {"company": "TST", "metric": "profit", "fiscal_year": 2024}),
    ("get_metric", {"company": "TST"}),
    ("compare_metric", {"companies": [], "metric": "revenue", "fiscal_years": [2024]}),
    ("delete_everything", {}),
])
def test_bad_calls_return_an_error_text_instead_of_crashing(name, args, config, registry):
    result, is_error = call(name, args, config, registry)
    assert is_error and result["error"]


def test_a_company_name_can_never_become_sql(config, registry):
    _, is_error = call("find_company", {"query": "TST'; drop table dim_company; --"}, config, registry)
    assert is_error
    _, is_error = call("find_company", {"query": "TST"}, config, registry)
    assert not is_error


def test_every_tool_is_described_to_the_model_strictly():
    tools = tool_definitions()
    assert {t["name"] for t in tools} == set(TOOLS)
    for t in tools:
        assert t["strict"] and t["input_schema"]["additionalProperties"] is False
        assert set(t["input_schema"]["required"]) == set(t["input_schema"]["properties"])

"""Finding the right company and year in a question, and ranking passages."""

import pytest

from analyst.config import load_config
from analyst.search import detect_filters, search


@pytest.mark.parametrize("question, tickers, years", [
    ("What was SAP's revenue in 2024?", {"SAP"}, {2024}),
    ("Microsofts Umsatz im GJ2023", {"MSFT"}, {2023}),
    ("What does the company do now?", set(), set()),  # "now" is not the ticker NOW
    ("Compare NOW and Workday, FY2024 and FY2025", {"NOW", "WDAY"}, {2024, 2025}),
])
def test_company_and_year_in_the_question(question, tickers, years):
    assert detect_filters(question, load_config()["companies"]) == (tickers, years)


@pytest.mark.parametrize("method", ["embedding", "bm25", "hybrid"])
def test_every_method_finds_the_right_passage(method, config):
    results = search("euro and dollar currency movements", config, method=method)
    assert "Currency movements" in results[0]["chunk"]["text"]


def test_without_a_year_only_the_newest_report_is_searched(config):
    found = search("Testcorp shortage of skilled engineers", config)
    assert {r["chunk"]["fiscal_year"] for r in found} == {2025}
    found = search("Testcorp shortage of skilled engineers in 2024", config)
    assert "engineers" in found[0]["chunk"]["text"]

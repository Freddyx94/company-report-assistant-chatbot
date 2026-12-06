"""Show which XBRL tags each company uses, and for how many of its last fiscal years.

Run from the project folder with a search pattern (a regular expression):
    .venv/bin/python -m ingestion.explore_concepts "^Revenue"
    .venv/bin/python -m ingestion.explore_concepts "(?i)employee"

Why: before mapping our metric names to tags (the metric_map), we need to see
which tags each company really uses. This reads only the cached files in
data/raw/ and downloads nothing.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from analyst.config import load_config
from ingestion.download_companyfacts import ticker_to_cik

ANNUAL_FORMS = {"10-K", "10-K/A", "20-F", "20-F/A"}
# Some companies (Adobe) use 52- or 53-week years, so "one year" is 350-380 days.
MIN_DAYS, MAX_DAYS = 350, 380
# A date counts as a fiscal year-end only if many one-year values end on it;
# this ignores the odd stray period a filing may contain.
MIN_VALUES_PER_YEAR_END = 20


def _date(text: str) -> dt.date:
    return dt.date.fromisoformat(text)


def annual_rows(facts: dict) -> tuple[list[dict], list[int]]:
    """Flatten one company facts file into annual values with a fiscal year.

    Flows (revenue, cash flow) count when they cover about one year.
    Balances (assets, cash) count when dated on a fiscal year-end.
    The fiscal year is the calendar year in which the period ends. We do not
    use the SEC's `fy` field: it labels the filing, not the value, and it is
    sometimes off (Salesforce's year ending January 2026 is labelled 2025).
    Returns the rows and the sorted list of fiscal years found.
    """
    rows = []
    for taxonomy, concepts in facts["facts"].items():
        for name, concept in concepts.items():
            for unit, values in concept["units"].items():
                for v in values:
                    if v.get("form") not in ANNUAL_FORMS:
                        continue
                    days = (_date(v["end"]) - _date(v["start"])).days if "start" in v else None
                    rows.append({"concept": f"{taxonomy}:{name}", "unit": unit, "end": v["end"], "days": days})

    ends = Counter(r["end"] for r in rows if r["days"] and MIN_DAYS <= r["days"] <= MAX_DAYS)
    year_ends = {end for end, n in ends.items() if n >= MIN_VALUES_PER_YEAR_END}

    annual = []
    for r in rows:
        is_one_year_flow = r["days"] is not None and MIN_DAYS <= r["days"] <= MAX_DAYS
        is_year_end_balance = r["days"] is None and r["end"] in year_ends
        if (is_one_year_flow and r["end"] in year_ends) or is_year_end_balance:
            annual.append({**r, "fiscal_year": _date(r["end"]).year})
    return annual, sorted({_date(e).year for e in year_ends})


def coverage_table(pattern: str, companies: dict[str, dict], n_years: int) -> None:
    """Print one line per matching tag: in how many of the last n_years each company reports it."""
    found: dict[tuple[str, str], dict[str, set[int]]] = defaultdict(dict)
    for ticker, facts in companies.items():
        rows, years = annual_rows(facts)
        recent = set(years[-n_years:])
        for r in rows:
            tag_name = r["concept"].split(":", 1)[1]
            if re.search(pattern, tag_name) and r["fiscal_year"] in recent:
                found[(r["concept"], r["unit"])].setdefault(ticker, set()).add(r["fiscal_year"])

    tickers = list(companies)
    print(f"{'tag':75} {'unit':9}" + "".join(f"{t:>6}" for t in tickers))
    for (concept, unit), by_ticker in sorted(found.items(), key=lambda kv: -len(kv[1])):
        cells = "".join(
            f"{f'{len(by_ticker[t])}/{n_years}' if t in by_ticker else '-':>6}" for t in tickers
        )
        print(f"{concept[:75]:75} {unit[:9]:9}{cells}")
    if not found:
        print("(no tag matches this pattern)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pattern", help='regular expression on the tag name, e.g. "^Revenue"')
    args = parser.parse_args()

    config = load_config()
    raw_dir: Path = config["paths"]["raw_dir"]
    ciks = ticker_to_cik(raw_dir / "company_tickers.json")
    companies = {}
    for company in config["companies"]:
        cik = ciks[company["ticker"]]
        path = raw_dir / "companyfacts" / f"CIK{cik:010d}.json"
        companies[company["ticker"]] = json.loads(path.read_text(encoding="utf-8"))

    coverage_table(args.pattern, companies, config["years"]["count"])


if __name__ == "__main__":
    main()

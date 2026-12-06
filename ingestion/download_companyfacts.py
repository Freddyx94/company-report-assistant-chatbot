"""Download the SEC "company facts" file for every company in config.yaml.

Run from the project folder:
    .venv/bin/python -m ingestion.download_companyfacts

A company facts file holds every number the company has reported to the SEC
in XBRL, across all its filings. Files are cached in data/raw/, so a second
run downloads nothing.
"""

from __future__ import annotations

import json
from pathlib import Path

from analyst.config import load_config, load_env
from ingestion.sec import fetch, user_agent


def ticker_to_cik(tickers_file: Path) -> dict[str, int]:
    """Map ticker -> CIK from the SEC's company_tickers.json.

    Why the CIK: it is the SEC's permanent ID for a company. Tickers can
    change or be reused; the CIK does not. The file looks like
    {"0": {"cik_str": 1234567, "ticker": "ABC", "title": "ABC CORP"}, ...}.
    """
    rows = json.loads(tickers_file.read_text(encoding="utf-8")).values()
    return {row["ticker"].upper(): int(row["cik_str"]) for row in rows}


def main() -> None:
    load_env()
    config = load_config()
    sec = config["sec"]
    agent = user_agent(sec["user_agent_env"])
    rate = sec["max_requests_per_second"]
    raw_dir: Path = config["paths"]["raw_dir"]

    tickers_file, _ = fetch(sec["company_tickers_url"], raw_dir / "company_tickers.json", agent, rate)
    ciks = ticker_to_cik(tickers_file)

    for company in config["companies"]:
        ticker = company["ticker"]
        if ticker not in ciks:
            raise SystemExit(f"Ticker {ticker} not found in company_tickers.json")
        cik = ciks[ticker]
        dest = raw_dir / "companyfacts" / f"CIK{cik:010d}.json"
        path, downloaded = fetch(sec["companyfacts_url"].format(cik=cik), dest, agent, rate)
        size_mb = path.stat().st_size / 1_000_000
        status = "downloaded" if downloaded else "cached"
        print(f"{ticker:5} CIK {cik:010d}  {size_mb:6.1f} MB  {status}")


if __name__ == "__main__":
    main()

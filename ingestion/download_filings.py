"""Find and download the annual reports (10-K, 20-F) for the fiscal years in the database.

Run from the project folder (after ingestion.build_database):
    .venv/bin/python -m ingestion.download_filings

Steps:
1. Read each company's in-scope fiscal years from the database. Stage 1 decided
   them, so the report text covers exactly the same years as the numbers.
2. Read each company's filing history from the SEC "submissions" API.
3. For each fiscal year, pick the original annual report whose period ends on
   that fiscal year-end. Amendments (10-K/A, 20-F/A) are skipped: they usually
   replace one part of a report, not the whole report.
4. Check that it is the same filing that first reported that year's revenue in
   the database. Two independent routes to the same filing.
5. Download its main document (the report itself, one HTML page) once.

Output: data/raw/filings/<TICKER>/<accession>/<document>.htm and the list of
chosen filings in data/raw/filings/filings.csv. The submissions files are
cached too; delete them to see filings made after the first run.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import duckdb

from analyst.config import PROJECT_ROOT, load_config, load_env
from ingestion.sec import fetch, user_agent

ANNUAL_FORMS = ("10-K", "20-F")
KEYS = ["accessionNumber", "filingDate", "reportDate", "form", "primaryDocument"]

YEARS_SQL = """
select f.cik, f.ticker, c.display_name, f.fiscal_year, f.fiscal_year_end, f.first_filing_url
from fct_annual_metrics f
join dim_company c on c.cik = f.cik
where f.metric = 'revenue'
order by f.ticker, f.fiscal_year
"""


def filing_rows(block: dict) -> list[dict]:
    """Turn the SEC's column layout ({"form": [...], "filingDate": [...]}) into one dict per filing."""
    return [dict(zip(KEYS, values)) for values in zip(*(block[k] for k in KEYS))]


def pick_annual_report(filings: list[dict], fiscal_year_end: str) -> dict | None:
    """The original 10-K/20-F for the period ending on fiscal_year_end (earliest filed, if several)."""
    matches = [f for f in filings if f["form"] in ANNUAL_FORMS and f["reportDate"] == fiscal_year_end]
    return min(matches, key=lambda f: f["filingDate"]) if matches else None


def company_filings(cik: int, needed_ends: list[str], sec: dict, raw_dir: Path, agent: str) -> list[dict]:
    """All filings needed to cover needed_ends, reading the extra history pages only if necessary.

    Why extra pages: "recent" holds the last 1,000 filings. Busy filers like
    Microsoft (many insider-trading forms) can push older annual reports out of it.
    """
    rate = sec["max_requests_per_second"]
    path, _ = fetch(sec["submissions_url"].format(cik=cik),
                    raw_dir / "submissions" / f"CIK{cik:010d}.json", agent, rate)
    data = json.loads(path.read_text(encoding="utf-8"))
    filings = filing_rows(data["filings"]["recent"])
    for page in data["filings"].get("files", []):
        if all(pick_annual_report(filings, end) for end in needed_ends):
            break
        page_path, _ = fetch(sec["submissions_page_url"].format(name=page["name"]),
                             raw_dir / "submissions" / page["name"], agent, rate)
        filings += filing_rows(json.loads(page_path.read_text(encoding="utf-8")))
    return filings


def main() -> None:
    load_env()
    config = load_config()
    sec = config["sec"]
    agent = user_agent(sec["user_agent_env"])
    raw_dir: Path = config["paths"]["raw_dir"]
    out_dir = raw_dir / "filings"

    with duckdb.connect(str(config["paths"]["duckdb"]), read_only=True) as con:
        years = con.execute(YEARS_SQL).fetchall()

    chosen: list[dict] = []
    problems: list[str] = []
    for cik in sorted({row[0] for row in years}):
        rows = [r for r in years if r[0] == cik]
        needed_ends = [r[4].isoformat() for r in rows]
        filings = company_filings(cik, needed_ends, sec, raw_dir, agent)

        for _, ticker, name, fiscal_year, fy_end, first_filing_url in rows:
            filing = pick_annual_report(filings, fy_end.isoformat())
            if filing is None:
                problems.append(f"{ticker} FY{fiscal_year}: no 10-K/20-F for the period ending {fy_end}")
                continue
            accession = filing["accessionNumber"]
            if f"/{accession}-index.htm" not in first_filing_url:
                problems.append(f"{ticker} FY{fiscal_year}: picked {accession}, "
                                f"but the database's first revenue filing is {first_filing_url}")

            folder = accession.replace("-", "")
            url = sec["document_url"].format(cik=cik, accession_folder=folder,
                                             document=filing["primaryDocument"])
            dest = out_dir / ticker / accession / filing["primaryDocument"]
            path, downloaded = fetch(url, dest, agent, sec["max_requests_per_second"])
            size_mb = path.stat().st_size / 1_000_000
            print(f"{ticker:5} FY{fiscal_year} {filing['form']:5} filed {filing['filingDate']}  "
                  f"{size_mb:5.1f} MB  {'downloaded' if downloaded else 'cached'}")
            chosen.append({
                "ticker": ticker, "company": name, "cik": cik, "form": filing["form"],
                "fiscal_year": fiscal_year, "fiscal_year_end": fy_end.isoformat(),
                "filing_date": filing["filingDate"], "accession_number": accession,
                "document_url": url, "local_path": str(path.relative_to(PROJECT_ROOT)),
                "size_bytes": path.stat().st_size,
            })

    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "filings.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(chosen[0]))
        writer.writeheader()
        writer.writerows(chosen)

    total_mb = sum(c["size_bytes"] for c in chosen) / 1_000_000
    print(f"\n{len(chosen)} reports, {total_mb:.0f} MB -> {out_dir / 'filings.csv'}")
    if problems:
        print("\nPROBLEMS:")
        print("\n".join(f"  {p}" for p in problems))
        raise SystemExit(1)
    print("Check passed: every report is the filing that first reported that year's revenue.")


if __name__ == "__main__":
    main()

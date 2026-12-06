"""Save the Stage 1 results from the database to results/ and print them as Markdown.

Run from the project folder (after ingestion.build_database):
    .venv/bin/python scripts/export_stage1_tables.py

Why: every number in FINDINGS.md must come from a saved run. This writes
  results/stage1_revenue_net_income.csv  revenue and net income, 5 years per company
  results/stage1_coverage.csv            years and restated values per company x metric
and prints the tables that go into FINDINGS.md.
"""

from __future__ import annotations

import csv
from pathlib import Path

import duckdb

from analyst.config import load_config

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

VALUES_SQL = """
select d.ticker, d.display_name, f.metric, f.label, f.fiscal_year, f.fiscal_year_end,
       f.value / 1000000 as value_millions, f.unit as currency, d.accounting_standard,
       d.fiscal_year_end_month, f.is_restated, f.first_reported_value / 1000000 as first_reported_millions,
       f.filed_date, f.filing_url
from fct_annual_metrics f join dim_company d on f.cik = d.cik
where f.metric in ('revenue', 'net_income')
order by d.ticker, f.metric, f.fiscal_year
"""

COVERAGE_SQL = """
select d.ticker, m.metric,
       count(f.fiscal_year) as years_reported,
       count(*) filter (where f.is_restated) as values_restated
from dim_company d
cross join (select distinct metric from metric_map) m
left join fct_annual_metrics f on f.cik = d.cik and f.metric = m.metric
group by d.ticker, m.metric
order by d.ticker, m.metric
"""


def query(con: duckdb.DuckDBPyConnection, sql: str) -> list[dict]:
    """Run a query and return rows as dicts (fetchall reads the result to the end)."""
    cursor = con.execute(sql)
    names = [c[0] for c in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"saved {len(rows)} rows -> {path}")


def markdown_table(rows: list[dict], metric: str) -> str:
    """One row per company, one column per fiscal year; * marks a restated value."""
    picked = [r for r in rows if r["metric"] == metric]
    years = sorted({r["fiscal_year"] for r in picked})
    header = "| Company | Currency | Standard | FY ends | " + " | ".join(f"FY{y}" for y in years) + " |"
    lines = [header, "|" + "---|" * (4 + len(years))]
    for ticker in sorted({r["ticker"] for r in picked}):
        mine = {r["fiscal_year"]: r for r in picked if r["ticker"] == ticker}
        first = next(iter(mine.values()))
        cells = []
        for y in years:
            r = mine.get(y)
            cells.append("" if r is None else f"{r['value_millions']:,.0f}{'*' if r['is_restated'] else ''}")
        lines.append(
            f"| {first['display_name']} | {first['currency']} | {first['accounting_standard']} | "
            f"{MONTHS[first['fiscal_year_end_month'] - 1]} | " + " | ".join(cells) + " |"
        )
    return "\n".join(lines)


def main() -> None:
    config = load_config()
    results_dir: Path = config["paths"]["results_dir"]
    with duckdb.connect(str(config["paths"]["duckdb"]), read_only=True) as con:
        values = query(con, VALUES_SQL)
        coverage = query(con, COVERAGE_SQL)

    write_csv(values, results_dir / "stage1_revenue_net_income.csv")
    write_csv(coverage, results_dir / "stage1_coverage.csv")

    for metric, title in (("revenue", "Revenue"), ("net_income", "Net income attributable to shareholders")):
        print(f"\n### {title} (millions)\n")
        print(markdown_table(values, metric))


if __name__ == "__main__":
    main()

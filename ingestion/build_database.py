"""Build the database: load the raw files into DuckDB, then run dbt (seeds, models, tests).

Run from the project folder:
    .venv/bin/python -m ingestion.build_database

Why a wrapper around dbt: dbt cannot read config.yaml. This script passes it
the two settings it needs from there (the DuckDB file and the number of years),
so they are written in one place only.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

from analyst.config import load_config
from ingestion.load_raw import load_raw


SPOT_CHECKS_SQL = """
select s.ticker, s.fiscal_year, s.expected_millions, f.value / 1000000 as database_millions
from spot_checks s
left join fct_annual_metrics f
    on f.ticker = s.ticker and f.fiscal_year = s.fiscal_year and f.metric = s.metric
where s.expected_millions is not null
order by s.ticker
"""


def print_spot_checks(db_path: Path) -> None:
    """Show each hand-checked figure next to the database value.

    Why: when the spot-check test fails, dbt only says "Got 1 result"; this shows
    which company and both numbers. Rows not filled in yet are left out on purpose,
    so the database value cannot influence the hand check.
    """
    try:
        with duckdb.connect(str(db_path)) as con:
            rows = con.execute(SPOT_CHECKS_SQL).fetchall()
    except duckdb.Error:
        return  # the seed or the fact table failed to build; dbt has already said why
    print("\nSpot checks (millions): ticker, fiscal year, filing text, database")
    for ticker, year, expected, database in rows:
        same = database is not None and abs(database - expected) < 0.5
        db_text = "missing" if database is None else f"{database:,.0f}"
        print(f"  {ticker:5} FY{year}  {expected:>12,.0f}  {db_text:>12}  {'match' if same else 'MISMATCH'}")


def main() -> None:
    config = load_config()
    paths = config["paths"]
    load_raw(paths["duckdb"], paths["raw_dir"], config["companies"])

    # profiles.yml reads the database path from this variable.
    os.environ["ANALYST_DUCKDB_PATH"] = str(paths["duckdb"])
    dbt_dir = str(paths["dbt_dir"])
    dbt_vars = json.dumps({"n_years": config["years"]["count"]})
    # --full-refresh: drop and recreate every table instead of refilling the old one.
    # Without it, dbt keeps a seed table's column types from an earlier run, so a
    # column that was empty then (typed integer) rejects the dates typed in later.
    # The whole database is rebuilt from data/raw/ anyway, and it takes under a second.
    args = ["build", "--full-refresh", "--project-dir", dbt_dir, "--profiles-dir", dbt_dir,
            "--vars", dbt_vars]
    result = dbtRunner().invoke(args)
    print_spot_checks(paths["duckdb"])
    if not result.success:
        raise SystemExit("dbt build failed: see the messages above.")


if __name__ == "__main__":
    main()

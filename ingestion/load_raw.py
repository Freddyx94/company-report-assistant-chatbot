"""Load the downloaded SEC files into DuckDB, unchanged (the "raw" layer).

Run from the project folder:
    .venv/bin/python -m ingestion.load_raw
(ingestion.build_database runs this for you before dbt.)

Why a raw layer: the files go into the database exactly as the SEC sent them.
Every rule (which values are annual, which tag counts as revenue, which
filing wins) lives in dbt, where it is written down and tested.
"""

from __future__ import annotations

from pathlib import Path

import duckdb

from analyst.config import load_config
from ingestion.download_companyfacts import ticker_to_cik

# The shape of a company facts file. Taxonomies and tag names are keys that
# differ per company, so they are MAPs (key -> value), not fixed columns.
# Telling DuckDB the shape up front keeps the nested data compact; reading
# it as untyped JSON and unpacking it ran out of memory.
_FACT = (
    'STRUCT("start" DATE, "end" DATE, val DOUBLE, accn VARCHAR, fy INTEGER, '
    "fp VARCHAR, form VARCHAR, filed DATE, frame VARCHAR)"
)
_FACTS = f"MAP(VARCHAR, MAP(VARCHAR, STRUCT(label VARCHAR, description VARCHAR, units MAP(VARCHAR, {_FACT}[]))))"


def _sql_list(paths: list[Path]) -> str:
    """Write paths as a SQL list literal: ['a.json', 'b.json']."""
    return "[" + ", ".join("'" + p.as_posix().replace("'", "''") + "'" for p in paths) + "]"


def load_raw(db_path: Path, raw_dir: Path, companies: list[dict]) -> None:
    """Create raw.companies and raw.companyfacts in the DuckDB file at db_path.

    Only the companies in config.yaml are loaded, so a company removed from
    the config also disappears from the database at the next build.
    """
    ciks = ticker_to_cik(raw_dir / "company_tickers.json")
    rows = [(c["ticker"], c["name"], ciks[c["ticker"]]) for c in companies]
    files = [raw_dir / "companyfacts" / f"CIK{cik:010d}.json" for _, _, cik in rows]

    db_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(db_path)) as con:
        con.execute("create schema if not exists raw")

        con.execute("create or replace table raw.companies (ticker varchar, display_name varchar, cik bigint)")
        con.executemany("insert into raw.companies values (?, ?, ?)", rows)

        con.execute(
            f"""
            create or replace table raw.companyfacts as
            select cik, entityName as entity_name, facts
            from read_json({_sql_list(files)},
                           columns = {{'cik': 'BIGINT', 'entityName': 'VARCHAR', 'facts': '{_FACTS}'}},
                           maximum_object_size = 200000000)
            """
        )
        n_files = con.execute("select count(*) from raw.companyfacts").fetchone()[0]
    print(f"raw.companies: {len(rows)} rows, raw.companyfacts: {n_files} files -> {db_path}")


def main() -> None:
    config = load_config()
    load_raw(config["paths"]["duckdb"], config["paths"]["raw_dir"], config["companies"])


if __name__ == "__main__":
    main()

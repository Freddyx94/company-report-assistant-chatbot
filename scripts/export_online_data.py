"""Copy the files the public app needs into online/files/ (these are committed to GitHub).

Run from the project folder (after ingestion.build_database and scripts/build_index.py):
    .venv/bin/python scripts/export_online_data.py

Why a copy: data/ and index/ are git-ignored because they are large and can be rebuilt. The
public app cannot rebuild them, so it gets only what it reads: two finished tables (not the
raw SEC files) and the search index. Run it again after the data or the index changes.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import duckdb

from analyst.config import load_config

TABLES = ("dim_company", "fct_annual_metrics")
INDEX_FILES = ("chunks.jsonl", "embeddings.npy")


def export(config: dict) -> list[Path]:
    paths = config["paths"]
    out: Path = paths["online_dir"]
    out.mkdir(parents=True, exist_ok=True)
    database = out / "analyst.duckdb"
    database.unlink(missing_ok=True)  # written new each time, so no old table can stay behind
    with duckdb.connect(str(database)) as con:
        source = str(paths["duckdb"]).replace("'", "''")
        con.execute(f"attach '{source}' as source (read_only)")
        for table in TABLES:
            con.execute(f"create table {table} as select * from source.main.{table}")
    for name in INDEX_FILES:
        shutil.copyfile(paths["index_dir"] / name, out / name)
    return [database, *(out / name for name in INDEX_FILES)]


def main() -> None:
    for path in export(load_config()):
        print(f"{path.stat().st_size / 1e6:6.1f} MB  {path}")


if __name__ == "__main__":
    main()

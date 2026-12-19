"""Read-only access to the numbers database built in Stage 1 (data/analyst.duckdb).

Why read-only: the assistant only looks things up. Opening the file read-only
means no tool, and no text a model writes, can change the data.
Why fixed queries: every query lives in tools.py with its parameters passed
separately (the "?" placeholders), so a company name can never become SQL code.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import duckdb


@lru_cache(maxsize=1)
def _connect(path: Path) -> duckdb.DuckDBPyConnection:
    if not path.exists():
        raise SystemExit(f"No database at {path}: build it with `.venv/bin/python -m ingestion.build_database`.")
    return duckdb.connect(str(path), read_only=True)


def query(path: Path, sql: str, params: list[Any] | None = None) -> list[dict[str, Any]]:
    """Run one SELECT and return the rows as dicts (column name -> value).

    A cursor per query, because Streamlit answers in several threads and one
    DuckDB connection should not be used by two threads at the same time.
    """
    cursor = _connect(path).cursor()
    try:
        cursor.execute(sql, params or [])
        names = [d[0] for d in cursor.description]
        return [dict(zip(names, row)) for row in cursor.fetchall()]
    finally:
        cursor.close()

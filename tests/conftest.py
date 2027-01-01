"""Shared set-up for all tests: a tiny database and index, and no way to spend money."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import analyst.config
import analyst.embed
import analyst.judge
import analyst.llm
import app.chat
from analyst.citations import SourceRegistry
from analyst.config import PROJECT_ROOT, load_config
from fixture_data import COMPANIES, FakeEmbedder, write_index, write_raw_files
from ingestion.load_raw import load_raw


@pytest.fixture(autouse=True)
def offline(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test may read the real .env, use an API key or load the big embedding model."""
    for module in (analyst.config, analyst.llm, analyst.judge, app.chat):
        monkeypatch.setattr(module, "load_env", lambda *args: None)
    for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        monkeypatch.delenv(name, raising=False)

    def no_api(*args: object, **kwargs: object) -> None:
        raise AssertionError("a test tried to use the real, paid model")

    monkeypatch.setattr(analyst.llm.AnthropicModel, "__init__", no_api)
    monkeypatch.setattr(analyst.judge.AnthropicJudge, "__init__", no_api)
    monkeypatch.setattr(analyst.embed, "_model", lambda config: FakeEmbedder())


@pytest.fixture(scope="session")
def built(tmp_path_factory: pytest.TempPathFactory) -> dict:
    """The database and index of the invented companies, built once for all tests.

    dbt runs in its own process: it keeps the database file open for writing, and the
    assistant opens it read-only. The spot checks are left out because they hold the
    hand-checked figures of the real companies.
    """
    root: Path = tmp_path_factory.mktemp("project")
    config = load_config()
    paths = {**config["paths"], "raw_dir": root / "raw", "duckdb": root / "test.duckdb",
             "index_dir": root / "index"}
    write_raw_files(paths["raw_dir"])
    write_index(paths["index_dir"])
    load_raw(paths["duckdb"], paths["raw_dir"], COMPANIES)
    dbt_dir = str(PROJECT_ROOT / "dbt_project")
    done = subprocess.run(
        [sys.executable, "-c", "import sys; from dbt.cli.main import dbtRunner; "
         "sys.exit(0 if dbtRunner().invoke(sys.argv[1:]).success else 1)",
         "build", "--project-dir", dbt_dir, "--profiles-dir", dbt_dir,
         "--target-path", str(root / "target"), "--log-path", str(root / "logs"),
         "--vars", json.dumps({"n_years": config["years"]["count"]}),
         "--exclude", "assert_spot_checks_match", "assert_spot_checks_filled"],
        env={**os.environ, "ANALYST_DUCKDB_PATH": str(paths["duckdb"]), "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"},
        capture_output=True, text=True)
    assert done.returncode == 0, f"dbt failed on the test data:\n{done.stdout[-3000:]}\n{done.stderr[-1000:]}"
    return {**config, "companies": COMPANIES, "paths": paths}


@pytest.fixture
def config(built: dict, tmp_path: Path) -> dict:
    """Settings for one test: the shared test data, and its own folders for anything written."""
    return {**built, "paths": {**built["paths"], "traces_dir": tmp_path / "traces",
                               "results_dir": tmp_path / "results"}}


@pytest.fixture
def registry() -> SourceRegistry:
    return SourceRegistry()

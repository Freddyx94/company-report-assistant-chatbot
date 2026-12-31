"""The spending limit counts every place where money is spent."""

import json

import pytest

from analyst.budget import log_other, remaining


def test_everything_after_the_limit_counts(config):
    config = {**config, "budget": {"limit_usd": 1.0, "set_on": "2026-01-10", "runs_before": ["old"]}}
    stage5 = config["paths"]["results_dir"] / "stage5"
    for run in ("old", "new"):
        (stage5 / run).mkdir(parents=True)
        (stage5 / run / "rows.jsonl").write_text(json.dumps({"cost_usd_total": 0.20}) + "\n")
    (stage5 / "new" / "errors.jsonl").write_text(json.dumps({"cost_usd": 0.05}) + "\n")  # failed calls cost too
    traces = config["paths"]["traces_dir"]
    traces.mkdir()
    for day in ("2026-01-09", "2026-01-10"):
        (traces / f"{day}.jsonl").write_text(json.dumps({"cost_usd": 0.10}) + "\n")
    log_other(config, "a check", 0.15)
    assert remaining(config) == pytest.approx(1.0 - 0.20 - 0.05 - 0.10 - 0.15)

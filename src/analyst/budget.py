"""The project's limit on API spending, set in config.yaml (budget).

Saheed set a limit for everything spent after the dev-v1 run. Before each paid step the
evaluation runner adds up what was spent since then and refuses to start a call that
could go over. Money is spent in three places, and all three are counted:

- evaluation runs: results/stage5/<run>/rows.jsonl and errors.jsonl
  (runs listed in budget.runs_before do not count: they were before the limit);
- one-off paid checks, such as the judge check: results/stage5/other_spending.jsonl;
- questions asked in the app or on the command line: data/traces/<date>.jsonl,
  from the day the limit was set.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def _lines(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def run_spent(run_dir: Path) -> float:
    """Money spent by one evaluation run. A row copied from an earlier run cost nothing here."""
    rows = sum(r.get("spent_in_run_usd", r["cost_usd_total"]) for r in _lines(run_dir / "rows.jsonl"))
    return rows + sum(e.get("cost_usd", 0.0) for e in _lines(run_dir / "errors.jsonl"))


def spent_since_limit(config: dict) -> float:
    settings = config["budget"]
    stage5 = config["paths"]["results_dir"] / "stage5"
    runs = sum(run_spent(d) for d in stage5.iterdir() if d.is_dir() and d.name not in settings["runs_before"]) \
        if stage5.exists() else 0.0
    other = sum(x["cost_usd"] for x in _lines(stage5 / "other_spending.jsonl"))
    traces = sum(t.get("cost_usd", 0.0)
                 for f in sorted(config["paths"]["traces_dir"].glob("*.jsonl")) if f.stem >= settings["set_on"]
                 for t in _lines(f))
    return runs + other + traces


def remaining(config: dict) -> float:
    return config["budget"]["limit_usd"] - spent_since_limit(config)


def log_other(config: dict, what: str, cost: float) -> None:
    """Record a paid step that is not an evaluation run, so the budget counts it."""
    path = config["paths"]["results_dir"] / "stage5" / "other_spending.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"when": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                            "what": what, "cost_usd": cost}) + "\n")

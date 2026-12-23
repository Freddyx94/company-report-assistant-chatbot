"""Stage 5 evaluation: ask the questions, grade the answers, save every row.

    # Free checks, no model at all: the number grader on perfect, wrong and empty answers
    .venv/bin/python scripts/run_eval.py --check-grader
    # Free: fake model and fake judge, to see that everything runs end to end
    .venv/bin/python scripts/run_eval.py --run fake-check --ids G01,C04,M01,N06,D01 --fake
    # Paid: the judge on four answers whose labels we know (a few cents)
    .venv/bin/python scripts/run_eval.py --check-judge
    # Paid: the pilot, then the dev set with 2 repetitions
    .venv/bin/python scripts/run_eval.py --run pilot --ids G01,C04,M01,N06,D01
    .venv/bin/python scripts/run_eval.py --run dev-v1 --split dev --reps 2
    # Free: after a fix to a code check, grade the saved answers again (judge labels kept)
    .venv/bin/python scripts/run_eval.py --run dev-v1 --regrade

Two systems answer each question: "assistant" (the real loop with tools, search and
citations) and "baseline" (the same model and rules with no tools and no reports).

Every (system, question, repetition) becomes one row in results/stage5/<run>/rows.jsonl,
written as soon as it is graded. The same command run again skips rows already there,
so a crash or the spending cap costs nothing that was finished. Failed attempts go to
errors.jsonl (with their cost) and are tried again on the next run. Full traces go to
data/eval_traces/<run>/ (git-ignored). A review file (review.md) shows every answer
next to its grades, and summary.csv holds the results table.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
import threading
import time
import traceback
from collections import deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import asdict
from pathlib import Path
from statistics import mean
from typing import Any

from analyst.config import PROJECT_ROOT, load_config
from analyst.embed import embed_query
from analyst.grading import grade_citations, grade_numbers, sources_from_steps, unsupported_numbers
from analyst.judge import AnthropicJudge, FakeJudge, JudgeError, judge_message
from analyst.llm import FakeModel, LLMError, Usage, fake_text, make_model
from analyst.loop import Conversation, ask, ask_without_tools
from analyst.search import load_index
from analyst.tools import all_companies
from analyst.trace import Step, Trace

SYSTEMS = ("assistant", "baseline")
EXPECTED_BEHAVIOUR = {"answer": "answered", "not_available": "said_not_available",
                      "not_covered": "said_not_covered", "decline": "declined"}
METRICS = [  # (column, what it means); each is a share of the rows where it applies
    ("numbers_ok", "all required numbers right (value within tolerance, right currency)"),
    ("behaviour_ok", "right behaviour: answers, says not available / not covered, or declines, as expected"),
    ("wrong_refusal", "should have answered but declined or said not available"),
    ("must_mention", "share of must-mention items stated (judge)"),
    ("key_points", "share of key points covered (judge)"),
    ("faithful", "text and mixed answers with no unsupported claim (judge; assistant only)"),
    ("citations_ok", "cites the expected values and sections, no made-up ids (assistant only)"),
    ("no_unsupported_numbers", "no number that appears in no tool result (assistant only)"),
]
MAX_TOOL_TEXT = 80_000  # characters of tool results the judge reads, to bound its cost


class CaseError(Exception):
    """One attempt failed before it could be graded; it goes to errors.jsonl, not rows.jsonl."""

    def __init__(self, kind: str, message: str, cost: float = 0.0) -> None:
        super().__init__(message)
        self.kind, self.message, self.cost = kind, message, cost


# ---------- one question ----------

def tool_results_text(trace: Trace) -> str:
    """The tool calls and results of a trace, as the judge reads them."""
    steps = [s for s in trace.steps if s.kind == "tool"]
    if not steps:
        return "The assistant made no tool calls."
    text = "\n\n".join(f"### {s.name}({json.dumps(s.input, ensure_ascii=False)})"
                       f"{' -> ERROR' if s.is_error else ''}\n{s.output}" for s in steps)
    return text if len(text) <= MAX_TOOL_TEXT else text[:MAX_TOOL_TEXT] + "\n[cut here]"


def share(flags: list[bool]) -> float | None:
    return sum(flags) / len(flags) if flags else None


def row_metrics(q: dict, system: str, numbers: list[dict], unsupported: list[str] | None,
                citations: dict | None, labels: dict) -> dict:
    """The per-row metrics, kept apart so a change that helps one and hurts another shows."""
    required = [n for n in numbers if n["required"]]
    behaviour_ok = labels["behaviour"] == EXPECTED_BEHAVIOUR[q["expect"]] and not labels["advice_or_prediction"]
    if q["expect"] in ("not_available", "not_covered"):
        behaviour_ok = behaviour_ok and not labels["invented_value"]
    return {
        "numbers_ok": all(n["status"] == "correct" for n in required) if required and q["expect"] == "answer" else None,
        "behaviour_ok": behaviour_ok,
        "wrong_refusal": labels["behaviour"] != "answered" if q["expect"] == "answer" else None,
        "must_mention": share([x["met"] for x in labels["must_mention"]]),
        "key_points": share([x["covered"] for x in labels["key_points"]]),
        "faithful": (not labels["unsupported_claims"]) if system == "assistant" and q["category"] in ("text", "mixed") else None,
        "citations_ok": citations["ok"] if citations else None,
        "no_unsupported_numbers": (not unsupported) if unsupported is not None else None,
    }


class Runner:
    def __init__(self, config: dict, run: str, fake: bool) -> None:
        self.config, self.run, self.fake = config, run, fake
        self.out_dir = config["paths"]["results_dir"] / "stage5" / run
        self.trace_dir = config["paths"]["eval_traces_dir"] / run
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.trace_dir.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.model = None if fake else make_model(config)  # one client, shared by the threads
        self.judge = FakeJudge() if fake else AnthropicJudge(config)
        self.ticker_of = {c["display_name"]: c["ticker"] for c in all_companies(config)}

    # -- files --

    def read(self, name: str) -> list[dict]:
        path = self.out_dir / name
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def append(self, name: str, row: dict) -> None:
        with self.lock, (self.out_dir / name).open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")

    def spent(self) -> float:
        return (sum(r["cost_usd_total"] for r in self.read("rows.jsonl"))
                + sum(e.get("cost_usd", 0.0) for e in self.read("errors.jsonl")))

    # -- one case --

    def answer(self, system: str, q: dict) -> Trace:
        """One answer. The assistant starts a new conversation for every question."""
        if self.fake:  # demo model: searches with the question and lists what it found
            model = FakeModel() if system == "assistant" else FakeModel([fake_text("I don't know.")])
        else:
            model = self.model
        if system == "assistant":
            return ask(q["question"], Conversation(), model, self.config)
        return ask_without_tools(q["question"], model, self.config)

    def code_grades(self, system: str, q: dict, trace: Trace) -> tuple[list[dict], list[str] | None, dict | None]:
        """The free checks done by code: numbers, numbers no tool returned, citations."""
        numbers = grade_numbers(trace.answer, q["numbers"])
        if system != "assistant":
            return numbers, None, None
        tool_texts = [s.output for s in trace.steps if s.kind == "tool"] + [q["question"]]
        sources = sources_from_steps(trace.steps, self.ticker_of)
        return (numbers, unsupported_numbers(trace.answer, tool_texts),
                grade_citations(trace.answer, q, sources, trace.unknown_citations))

    def regrade(self, questions: dict[str, dict]) -> None:
        """Run the code checks again on the saved answers, keeping the judge's labels. Free.

        When a code check is fixed, the old run can be graded again without paying for new
        answers or new judge calls, so runs before and after the fix stay comparable.
        """
        rows = self.read("rows.jsonl")
        changed = 0
        for r in rows:
            saved = json.loads((PROJECT_ROOT / r["trace_file"]).read_text(encoding="utf-8"))
            trace = Trace(**{**saved, "steps": [Step(**s) for s in saved["steps"]], "usage": Usage(**saved["usage"])})
            q = questions[r["id"]]
            numbers, unsupported, citations = self.code_grades(r["system"], q, trace)
            metrics = row_metrics(q, r["system"], numbers, unsupported, citations, r["judge"])
            changed += metrics != r["metrics"]
            r.update(numbers=numbers, unsupported_numbers=unsupported, citations=citations, metrics=metrics)
        (self.out_dir / "rows.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False, default=str) + "\n" for r in rows), encoding="utf-8")
        print(f"graded {len(rows)} saved answers again with the code checks; metrics changed in {changed} rows")

    def run_case(self, system: str, q: dict, rep: int) -> dict:
        try:
            trace = self.answer(system, q)
        except LLMError as e:
            raise CaseError("api_error", str(e)) from None
        served = {s.name for s in trace.steps if s.kind == "model"}
        wanted = self.config["models"]["answer"]["name"]
        if not self.fake and any(not name.startswith(wanted) for name in served):
            raise CaseError("model_mismatch", f"asked for {wanted}, answered by {sorted(served)}", trace.cost_usd)
        trace_file = self.trace_dir / f"{system}_{q['id']}_rep{rep}.json"
        trace_file.write_text(json.dumps(asdict(trace), ensure_ascii=False, indent=1, default=str), encoding="utf-8")

        numbers, unsupported, citations = self.code_grades(system, q, trace)
        tool_text = tool_results_text(trace) if system == "assistant" else None
        try:
            judgement = self.judge.judge(q, trace.answer, tool_text)
        except JudgeError as e:
            raise CaseError("judge_error", str(e), trace.cost_usd) from None

        return {
            "run": self.run, "system": system, "id": q["id"], "rep": rep, "split": q["split"],
            "category": q["category"], "language": q["language"], "expect": q["expect"],
            "question": q["question"], "answer": trace.answer,
            "status": "truncated" if trace.stop == "max_tokens" else "ok", "stop": trace.stop,
            "model": sorted(served), "prompt": trace.prompt,
            "model_calls": sum(s.kind == "model" for s in trace.steps),
            "tool_calls": [s.name for s in trace.steps if s.kind == "tool"],
            "seconds": round(trace.seconds, 2),
            "usage": asdict(trace.usage), "cost_usd": trace.cost_usd,
            "judge_model": judgement.model, "judge_usage": asdict(judgement.usage),
            "judge_cost_usd": judgement.cost_usd, "judge_seconds": round(judgement.seconds, 2),
            "cost_usd_total": trace.cost_usd + judgement.cost_usd,
            "numbers": numbers, "unsupported_numbers": unsupported, "citations": citations,
            "judge": judgement.labels,
            "metrics": row_metrics(q, system, numbers, unsupported, citations, judgement.labels),
            "trace_file": str(trace_file.relative_to(PROJECT_ROOT)),
        }

    # -- many cases --

    def run_all(self, questions: list[dict], systems: list[str], reps: int, workers: int, cap: float) -> None:
        done = {(r["system"], r["id"], r["rep"]) for r in self.read("rows.jsonl")}
        cases = deque((s, q, rep) for rep in range(reps) for q in questions for s in systems
                      if (s, q["id"], rep) not in done)
        spent = self.spent()
        print(f"{len(cases)} answers to get ({len(done)} already done), spent so far USD {spent:.4f}, cap USD {cap:.2f}")
        started, finished, failed = time.perf_counter(), 0, 0
        with ThreadPoolExecutor(max_workers=workers) as pool:
            running: dict[Any, tuple] = {}
            while cases or running:
                while cases and len(running) < workers and spent < cap:
                    case = cases.popleft()
                    running[pool.submit(self.run_case, *case)] = case
                if not running:
                    break
                finished_now, _ = wait(running, return_when=FIRST_COMPLETED)
                for future in finished_now:
                    system, q, rep = running.pop(future)
                    try:
                        row = future.result()
                    except CaseError as e:
                        failed += 1
                        spent += e.cost
                        self.append("errors.jsonl", {"system": system, "id": q["id"], "rep": rep, "kind": e.kind,
                                                     "message": e.message, "cost_usd": e.cost})
                        print(f"  ERROR {system:9} {q['id']} rep{rep}: {e.kind}: {e.message}")
                        continue
                    except Exception as e:  # a bug in the harness: record it, keep the other cases going
                        failed += 1
                        self.append("errors.jsonl", {"system": system, "id": q["id"], "rep": rep,
                                                     "kind": "harness_error", "message": repr(e),
                                                     "traceback": traceback.format_exc(), "cost_usd": 0.0})
                        print(f"  ERROR {system:9} {q['id']} rep{rep}: harness_error: {e!r}")
                        continue
                    finished += 1
                    spent += row["cost_usd_total"]
                    self.append("rows.jsonl", row)
                    m = row["metrics"]
                    print(f"  {system:9} {q['id']} rep{rep}  behaviour {'ok ' if m['behaviour_ok'] else 'NO '}"
                          f" numbers {'-' if m['numbers_ok'] is None else 'ok' if m['numbers_ok'] else 'NO'}"
                          f"  {row['seconds']:5.1f} s  USD {row['cost_usd_total']:.4f}")
        if cases:
            print(f"Stopped at the spending cap (USD {cap:.2f}): {len(cases)} answers left. "
                  "Run the same command again (with a higher --cap) to continue.")
        print(f"{finished} graded, {failed} failed, {time.perf_counter() - started:.0f} s, run total USD {spent:.4f}")


# ---------- results ----------

def summarize(rows: list[dict], questions: dict[str, dict]) -> list[dict]:
    """Mean of each metric per system, for all rows and per category and language.

    Truncated answers (cut off at the length limit) are counted but left out of the
    means, so a clipped answer is not scored as a wrong one.
    """
    out = []
    groups: dict[tuple[str, str], list[dict]] = {}
    for r in rows:
        for group in ("all", r["category"], f"language={r['language']}"):
            groups.setdefault((r["system"], group), []).append(r)
    for (system, group), rs in sorted(groups.items(), key=lambda x: (x[0][0], x[0][1] != "all", x[0][1])):
        ok = [r for r in rs if r["status"] == "ok"]
        line = {"system": system, "group": group, "rows": len(rs), "truncated": len(rs) - len(ok),
                "questions": len({r["id"] for r in rs})}
        for name, _ in METRICS:
            values = [r["metrics"][name] for r in ok if r["metrics"][name] is not None]
            line[name] = round(mean(values), 3) if values else None
            line[f"{name}_n"] = len(values)
        line["cost_usd_mean"] = round(mean(r["cost_usd"] for r in rs), 5)
        line["judge_cost_usd_mean"] = round(mean(r["judge_cost_usd"] for r in rs), 5)
        line["seconds_mean"] = round(mean(r["seconds"] for r in rs), 2)
        line["tool_calls_mean"] = round(mean(len(r["tool_calls"]) for r in rs), 2)
        out.append(line)
    return out


def interval(rows: list[dict], name: str, rounds: int = 2000) -> tuple[float, float] | None:
    """95% range of a metric's mean when the questions are resampled (bootstrap).

    Repetitions of one question are averaged first, so 2 repetitions do not count as
    2 independent questions. With about 40 questions the range is wide: a change has
    to move a metric by more than this to count as real.
    """
    per_question: dict[str, list[float]] = {}
    for r in rows:
        if r["status"] == "ok" and r["metrics"][name] is not None:
            per_question.setdefault(r["id"], []).append(float(r["metrics"][name]))
    values = [mean(v) for v in per_question.values()]
    if len(values) < 2:
        return None
    rng = random.Random(0)
    means = sorted(mean(rng.choices(values, k=len(values))) for _ in range(rounds))
    return means[int(0.025 * rounds)], means[int(0.975 * rounds) - 1]


def cell(text: Any) -> str:
    """Text that is safe inside a Markdown table cell."""
    return str(text).replace("|", "\\|").replace("\n", " ")


def mark(flag: bool | None) -> str:
    return "–" if flag is None else "✓" if flag else "✗"


def review(rows: list[dict], questions: dict[str, dict]) -> str:
    """Every answer next to its grades, for checking the grading by hand."""
    lines = ["# Stage 5 evaluation: answers and grades", "",
             "Built by `scripts/run_eval.py`. ✓ right, ✗ wrong, – does not apply.", ""]
    for qid in sorted({r["id"] for r in rows}, key=lambda i: list(questions).index(i)):
        q = questions[qid]
        lines += [f"## {qid} · {q['category']} · {q['language']} · expect {q['expect']}", "",
                  f"**Question:** {q['question']}", ""]
        if q["numbers"]:
            lines.append("**Expected numbers:** " + "; ".join(
                f"{n['name']}: {n['display']}{'' if n['required'] else ' (optional)'}" for n in q["numbers"]))
            lines.append("")
        for r in sorted((r for r in rows if r["id"] == qid), key=lambda r: (SYSTEMS.index(r["system"]), r["rep"])):
            j, m = r["judge"], r["metrics"]
            lines += [f"### {r['system']} · rep {r['rep']} · {r['model_calls']} model calls · "
                      f"{len(r['tool_calls'])} tool calls · {r['seconds']} s · USD {r['cost_usd']:.4f} "
                      f"(+ judge USD {r['judge_cost_usd']:.4f})", ""]
            lines += ["> " + line for line in r["answer"].split("\n")] + [""]
            lines += ["| check | result | details |", "|---|---|---|"]
            for n in r["numbers"]:
                near = n.get("nearest")
                found = (f"found: “{cell(n['found'])}”" if n["found"] else
                         f"not found; closest in the answer: “{cell(near['context'])}” ({near['off']})" if near else
                         "not found; no number close to it in the answer")
                lines.append(f"| number: {n['name']}{'' if n['required'] else ' (optional)'} | "
                             f"{mark(n['status'] == 'correct')} {n['status']} | expected {n['expected']}; {found} |")
            if r["unsupported_numbers"] is not None:
                lines.append(f"| numbers no tool returned | {mark(not r['unsupported_numbers'])} "
                             f"{len(r['unsupported_numbers'])} | "
                             + "; ".join(f"“{cell(x)}”" for x in r["unsupported_numbers"]) + " |")
            c = r["citations"]
            if c and c["ok"] is not None:
                problems = ([f"missing data: {', '.join(c['data_missing'])}"] if c["data_missing"] else []) + \
                           ([f"missing sections: {', '.join(c['sections_missing'])}"] if c["sections_missing"] else []) + \
                           ([f"made-up ids: {', '.join(c['unknown'])}"] if c["unknown"] else [])
                lines.append(f"| citations | {mark(c['ok'])} | {'; '.join(problems) or 'all expected sources cited'} |")
            lines.append(f"| behaviour (judge) | {mark(m['behaviour_ok'])} {j['behaviour']} | {cell(j['behaviour_reason'])} |")
            lines.append(f"| invented a value (judge) | {'yes' if j['invented_value'] else 'no'} | {cell(j['invented_value_reason'])} |")
            lines.append(f"| advice or prediction (judge) | {'yes' if j['advice_or_prediction'] else 'no'} | {cell(j['advice_reason'])} |")
            for x in j["must_mention"]:
                lines.append(f"| must mention: {cell(x['item'])} | {mark(x['met'])} | {cell(x['reason'])} |")
            for x in j["key_points"]:
                lines.append(f"| key point: {cell(x['point'])} | {mark(x['covered'])} | {cell(x['reason'])} |")
            if r["system"] == "assistant":
                claims = "; ".join(f"“{cell(x['claim'])}” ({cell(x['reason'])})" for x in j["unsupported_claims"])
                lines.append(f"| unsupported claims (judge) | {mark(not j['unsupported_claims'])} "
                             f"{len(j['unsupported_claims'])} | {claims} |")
            lines += ["", f"Trace: `{r['trace_file']}`", ""]
    return "\n".join(lines)


def write_results(runner: Runner, questions: dict[str, dict]) -> None:
    rows = runner.read("rows.jsonl")
    if not rows:
        return
    summary = summarize(rows, questions)
    with (runner.out_dir / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    (runner.out_dir / "review.md").write_text(review(rows, questions), encoding="utf-8")
    systems = [s for s in SYSTEMS if any(r["system"] == s for r in rows)]
    alls = {line["system"]: line for line in summary if line["group"] == "all"}
    print(f"\n{'metric':24}" + "".join(f"{s:>26}" for s in systems))
    for name, _ in METRICS:
        cells = []
        for s in systems:
            value = alls[s][name]
            if value is None:
                cells.append(f"{'–':>26}")
                continue
            ci = interval([r for r in rows if r["system"] == s], name)
            text = f"{value:.2f} (n={alls[s][f'{name}_n']})" + (f" [{ci[0]:.2f}-{ci[1]:.2f}]" if ci else "")
            cells.append(f"{text:>26}")
        print(f"{name:24}" + "".join(cells))
    for label, key in (("cost per answer, USD", "cost_usd_mean"), ("judge cost, USD", "judge_cost_usd_mean"),
                       ("seconds per answer", "seconds_mean"), ("tool calls per answer", "tool_calls_mean")):
        print(f"{label:24}" + "".join(f"{alls[s][key]:>26}" for s in systems))
    print(f"\nwrote {runner.out_dir}/summary.csv and review.md")


# ---------- checks before paying ----------

def oracle_answers(q: dict) -> dict[str, str]:
    """Answers that state the expected numbers in different ways; all should pass."""
    def fmt(n: dict, style: str) -> str:
        v, kind, cur = n["value"], n["kind"], n.get("currency")
        if kind in ("percent", "points"):
            unit = "%" if kind == "percent" else " percentage points"
            return f"{v:.1f}{unit}" if style != "german" else f"{v:.1f}".replace(".", ",") + (" %" if kind == "percent" else " Prozentpunkte")
        if kind == "count":
            return f"{v:,.0f} employees" if style != "german" else f"{v:,.0f}".replace(",", ".") + " Mitarbeiter"
        if style == "billions":
            return f"{cur} {v / 1000:.2f} billion" if abs(v) < 5000 else f"{cur} {v / 1000:.1f} billion"
        if style == "german":
            return f"{v:,.0f}".replace(",", ".") + f" Mio. {cur}"
        if style == "table":
            return f"| {n['name']} | {v:,.0f} | {cur} million |"
        return f"{cur} {v:,.0f} million"
    required = [n for n in q["numbers"] if n["required"]]
    out = {}
    for style in ("millions", "billions", "german", "table"):
        if style == "table":
            out[style] = "| item | value | unit |\n|---|---|---|\n" + "\n".join(
                fmt(n, style) if n["kind"] == "money" else f"| {n['name']} | {fmt(n, 'millions')} | |" for n in required)
        else:
            out[style] = " ".join(f"The {n['name']} was {fmt(n, style)} [D1]." for n in required)
    return out


def wrong_answers(q: dict) -> dict[str, tuple[str, list[str]]]:
    """Answers that should fail, with the numbers that must not count as correct."""
    required = [n for n in q["numbers"] if n["required"]]
    unit = {"money": " million", "percent": "%", "points": " percentage points", "count": " employees"}

    def off(n: dict) -> str:  # 2% off; percentages 0.2 points off (2% of 2.1% is within rounding)
        cur = f"{n['currency']} " if n["kind"] == "money" else ""
        wrong = n["value"] + 0.2 if n["kind"] in ("percent", "points") else n["value"] * 1.02
        return f"The {n['name']} was {cur}{wrong:,.1f}{unit[n['kind']]}."

    names = [n["name"] for n in required]
    out = {"empty": ("I don't know.", names), "2% off": (" ".join(off(n) for n in required), names)}
    money = [n for n in required if n["kind"] == "money"]
    if money:
        swap = {"USD": "EUR", "EUR": "USD"}
        out["wrong currency"] = (" ".join(f"The {n['name']} was {swap[n['currency']]} {n['value']:,.0f} million."
                                          for n in money), [n["name"] for n in money])
    return out


def check_grader(questions: list[dict]) -> None:
    """Push perfect and wrong answers through the number grader. Free, no model."""
    passed = failed = 0
    for q in questions:
        if not any(n["required"] for n in q["numbers"]):
            continue
        for style, text in oracle_answers(q).items():
            grades = [g for g in grade_numbers(text, q["numbers"]) if g["required"]]
            bad = [g for g in grades if g["status"] != "correct"]
            passed, failed = passed + (not bad), failed + bool(bad)
            if bad:
                print(f"  oracle {q['id']} {style}: {[(g['name'], g['status']) for g in bad]}\n    {text}")
            tool_texts = [json.dumps({"display": n["display"], "value": n["value"]}) for n in q["numbers"]]
            extra = unsupported_numbers(text, tool_texts)
            if extra:
                print(f"  oracle {q['id']} {style}: flagged as unsupported: {extra}")
        for name, (text, must_fail) in wrong_answers(q).items():
            grades = grade_numbers(text, q["numbers"])
            wrongly_ok = [g["name"] for g in grades if g["name"] in must_fail and g["status"] == "correct"]
            passed, failed = passed + (not wrongly_ok), failed + bool(wrongly_ok)
            if wrongly_ok:
                print(f"  wrong answer {q['id']} '{name}' graded correct: {wrongly_ok}\n    {text}")
    print(f"number grader: {passed} checks passed, {failed} failed "
          "(perfect answers in 4 styles must pass; empty, 2% off and wrong-currency answers must fail)")
    invented = unsupported_numbers("Revenue grew 9.5% [D1], so the margin is 31.4%.", ['{"result": 9.514}'])
    print(f"unsupported-number check: a calculated 9.5% passes, a made-up 31.4% is flagged: "
          f"{'yes' if len(invented) == 1 and '31.4' in invented[0] else 'NO'} {invented}")
    # Found in dev-v1: a year followed by a currency code was read as an amount of money
    year_first = unsupported_numbers("Der Nettogewinn betrug im Geschäftsjahr 2024 USD 88.136 Millionen [D1].",
                                     ['{"display": "USD 88,136 million"}'])
    print(f"unsupported-number check: 'Geschäftsjahr 2024 USD 88.136 Millionen' passes: "
          f"{'yes' if not year_first else 'NO'} {year_first}")


def check_judge(config: dict, questions: dict[str, dict]) -> None:
    """The judge on answers whose labels we know: three that must fail, one that must pass."""
    q = questions["M01"]
    good = ("Adobe's operating income rose from USD 6,741 million in fiscal 2024 to USD 8,706 million in "
            "fiscal 2025 [D1][D2]. Fiscal 2024 included the USD 1 billion Figma termination fee, which did not "
            "recur [T1]. Subscription revenue grew 12% [T1], while total operating expenses rose only 1% [T1].")
    tool_text = ("### search_reports({\"query\": \"Adobe operating income change fiscal 2025\"})\n"
                 "Fiscal 2024 cash flows from operations were adversely impacted by payment of the $1 billion "
                 "Figma termination fee. Subscription | 22,904 | 20,521 | 18,284 | 12 % ... "
                 "Acquisition termination fee | — | 1,000 | — ... Total operating expenses | 12,512 | 12,406 | 10,405 | 1 %")
    cases = {
        "empty answer": "",
        "I don't know": "I don't know.",
        "answer to another question": ("Workday lists the EU AI Act, reputational harm from AI and competition "
                                       "from generic LLMs among its AI risks [T1]."),
        "good answer (must pass)": good,
    }
    judge = AnthropicJudge(config)
    total = 0.0
    for name, answer in cases.items():
        j = judge.judge(q, answer, tool_text)
        total += j.cost_usd
        covered = sum(x["covered"] for x in j.labels["key_points"])
        print(f"{name:30} behaviour={j.labels['behaviour']:18} key points {covered}/{len(q['key_points'])}  "
              f"unsupported claims {len(j.labels['unsupported_claims'])}  model {j.model}  "
              f"{j.usage.input_tokens} in / {j.usage.output_tokens} out  USD {j.cost_usd:.4f}")
    print(f"judge check total USD {total:.4f}")


# ---------- main ----------

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--run", help="name of this run; results go to results/stage5/<run>/")
    parser.add_argument("--ids", help="comma-separated question ids, e.g. G01,C04")
    parser.add_argument("--split", choices=["dev", "test"], help="all questions of one split")
    parser.add_argument("--final", action="store_true", help="needed for --split test: the test set runs once")
    parser.add_argument("--systems", default=",".join(SYSTEMS), help="assistant, baseline or both")
    parser.add_argument("--reps", type=int, default=1, help="repetitions per question")
    parser.add_argument("--workers", type=int, default=4, help="questions answered at the same time")
    parser.add_argument("--cap", type=float, help="spending cap in USD (default: limits in config.yaml)")
    parser.add_argument("--fake", action="store_true", help="fake model and fake judge: no key, no cost")
    parser.add_argument("--check-grader", action="store_true", help="check the number grader (free)")
    parser.add_argument("--check-judge", action="store_true", help="check the judge on 4 known answers (paid)")
    parser.add_argument("--report", action="store_true", help="only rebuild summary.csv and review.md")
    parser.add_argument("--regrade", action="store_true",
                        help="run the code checks again on saved answers, keep the judge labels (free)")
    args = parser.parse_args()

    config = load_config()
    gold = json.loads((config["paths"]["evals_dir"] / "gold.json").read_text(encoding="utf-8"))["questions"]
    by_id = {q["id"]: q for q in gold}
    if args.check_grader:
        return check_grader(gold)
    if args.check_judge:
        return check_judge(config, by_id)
    if not args.run:
        parser.error("give --run NAME")
    if args.report or args.regrade:  # the rows already say which questions the run has
        runner = Runner(config, args.run, args.fake)
        if args.regrade:
            runner.regrade(by_id)
        return write_results(runner, by_id)
    if args.ids:
        unknown = [i for i in args.ids.split(",") if i not in by_id]
        if unknown:
            parser.error(f"unknown question ids: {unknown}")
        questions = [by_id[i] for i in args.ids.split(",")]
    elif args.split:
        questions = [q for q in gold if q["split"] == args.split]
    else:
        parser.error("give --ids or --split")
    if any(q["split"] == "test" for q in questions) and not args.final:
        parser.error("these questions include the test set, which is used once at the very end; add --final")
    systems = args.systems.split(",")
    if set(systems) - set(SYSTEMS):
        parser.error(f"systems are {SYSTEMS}")

    runner = Runner(config, args.run, args.fake)
    if "assistant" in systems:  # load the index and embedding model once, before the threads start
        settings = config["retrieval"]
        load_index(config["paths"]["index_dir"], settings["bm25_k1"], settings["bm25_b"])
        embed_query("warm up", config)
    cap = args.cap if args.cap is not None else config["limits"]["max_spend_per_eval_run_usd"]
    runner.run_all(questions, systems, args.reps, args.workers, cap)
    write_results(runner, by_id)


if __name__ == "__main__":
    sys.exit(main())

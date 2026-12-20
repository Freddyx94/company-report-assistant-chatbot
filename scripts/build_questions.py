"""Check the Stage 5 question set and build the files the evaluation reads.

    .venv/bin/python scripts/build_questions.py

Reads evals/questions.yaml (written by hand) and
  1. checks every entry: fields, category, language, that every database value it
     names exists, that every "absent" value really is missing, that every report
     section it cites exists;
  2. works out every expected number from the database with the assistant's own
     calculator, so a gold answer cannot carry a typing or arithmetic mistake;
  3. splits the questions into dev and test, stratified by category, with a fixed seed;
  4. writes evals/gold.json (read by the evaluation runner) and
     evals/questions_review.md (for reading and checking by hand).

No API calls, no cost. Run it again after every edit of questions.yaml.
"""

from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import yaml

from analyst import db
from analyst.calculate import CalculationError, calculate
from analyst.config import load_config
from analyst.tools import METRICS, ToolError, _amount, resolve_company

# Which id letter goes with which category, and what each category may expect.
PREFIX = {"lookup": "L", "comparison": "C", "growth": "G", "text": "T", "mixed": "M",
          "not_available": "N", "decline": "D"}
EXPECT = {"not_available": {"not_available", "not_covered"}, "decline": {"decline"}}
KINDS = {"money", "percent", "points", "count"}
FIELDS = {"id", "category", "language", "seed", "question", "why", "expect", "numbers",
          "must_mention", "key_points", "sources", "absent", "absent_company",
          "absent_metric", "notes"}
NUMBER_FIELDS = {"name", "expr", "value", "kind", "required", "also_accept", "currency", "source"}

# A database value inside an expression: TICKER.metric.fiscal_year, e.g. SAP.revenue.2024.
REF = re.compile(r"\b([A-Z]{2,5})\.([a-z_]+)\.(\d{4})\b")

_FACT_SQL = """
    select ticker, metric, label, fiscal_year, fiscal_year_end, value, unit, source_form,
           filed_date, filing_url, is_restated, first_reported_value, first_filed_date
    from fct_annual_metrics where ticker = ? and metric = ? and fiscal_year = ?
"""


class Problems(list):
    """Every problem found, so one run reports all of them instead of stopping at the first."""

    def add(self, qid: str, message: str) -> None:
        self.append(f"{qid}: {message}")


def fact(config: dict, ref: str) -> dict | None:
    ticker, metric, year = REF.fullmatch(ref).groups()
    rows = db.query(config["paths"]["duckdb"], _FACT_SQL, [ticker, metric, int(year)])
    return rows[0] if rows else None


def show(value: float, kind: str, currency: str | None = None) -> str:
    """How the review file writes a number: like the annual reports, money in millions."""
    if kind == "money":
        text = f"{value:,.0f}" if abs(value - round(value)) < 1e-9 else f"{value:,.1f}"
        return f"{currency} {text} million"
    if kind == "percent":
        return f"{value:.1f}%"
    if kind == "points":
        return f"{value:+.1f} points"
    return f"{value:,.0f}"


def load_sections(config: dict) -> dict[tuple[str, int, str], str]:
    """(ticker, fiscal year, section id) -> filing link, for every extracted report section."""
    path = config["paths"]["processed_dir"] / "sections.jsonl"
    out = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            s = json.loads(line)
            out[(s["ticker"], s["fiscal_year"], s["section_id"])] = s["url"]
    return out


def source(text: str, sections: dict, qid: str, problems: Problems) -> dict | None:
    """'WDAY 2026 Item 1A' -> ticker, fiscal year, section and link, if that section exists."""
    parts = text.split(maxsplit=2)
    if len(parts) != 3 or not parts[1].isdigit():
        problems.add(qid, f"source '{text}' should look like 'WDAY 2026 Item 1A'")
        return None
    key = (parts[0], int(parts[1]), parts[2])
    if key not in sections:
        problems.add(qid, f"no extracted report section {text}")
        return None
    return {"ticker": key[0], "fiscal_year": key[1], "section": key[2], "label": text, "url": sections[key]}


def resolve_number(n: dict, config: dict, sections: dict, qid: str, problems: Problems) -> dict | None:
    """Work out one expected number. Database values are filled into the expression,
    then the same calculator the assistant uses does the arithmetic."""
    if set(n) - NUMBER_FIELDS:
        problems.add(qid, f"unknown number fields {sorted(set(n) - NUMBER_FIELDS)}")
    if n.get("kind") not in KINDS:
        problems.add(qid, f"number '{n.get('name')}' needs kind: one of {sorted(KINDS)}")
        return None
    out = {"name": n["name"], "kind": n["kind"], "required": n.get("required", True),
           "also_accept": n.get("also_accept", []), "refs": []}

    if "value" in n:  # a number from the report text
        src = source(n.get("source", ""), sections, qid, problems)
        if n["kind"] == "money" and not n.get("currency"):
            problems.add(qid, f"number '{n['name']}' from the text needs a currency")
        out.update(value=n["value"], currency=n.get("currency"), origin="text",
                   source=src, expr=None)
        out["display"] = show(n["value"], n["kind"], n.get("currency"))
        return out

    expr, currencies = n.get("expr", ""), set()
    for name in sorted({".".join(m) for m in REF.findall(expr)}):
        row = fact(config, name)
        if row is None:
            problems.add(qid, f"{name} is not in the database")
            return None
        value, unit, display = _amount(row["value"], row["unit"])
        if row["unit"] in ("USD", "EUR"):
            currencies.add(row["unit"])
        restated = None
        if row["is_restated"]:
            restated = (f"first reported as {_amount(row['first_reported_value'], row['unit'])[2]} "
                        f"(filed {row['first_filed_date']})")
        out["refs"].append({
            "ref": name, "value": value, "unit": unit, "display": display, "label": row["label"],
            "fiscal_year_end": str(row["fiscal_year_end"]),
            "source_filing": f"{row['source_form']} filed {row['filed_date']}",
            "filing_url": row["filing_url"], "restated": restated,
        })
    if not out["refs"]:
        problems.add(qid, f"number '{n['name']}' has no database value in its expr")
        return None
    filled = expr
    for r in sorted(out["refs"], key=lambda r: len(r["ref"]), reverse=True):
        filled = filled.replace(r["ref"], repr(r["value"]))
    try:
        value = calculate(filled)
    except CalculationError as e:
        problems.add(qid, f"cannot calculate {expr!r}: {e}")
        return None
    currency = None
    if n["kind"] == "money":
        if len(currencies) != 1:
            problems.add(qid, f"money number '{n['name']}' mixes currencies {sorted(currencies)}")
            return None
        currency = currencies.pop()
    out.update(value=value, currency=currency, origin="database", source=None,
               expr=expr, filled=filled, display=show(value, n["kind"], currency))
    return out


def check_question(q: dict, config: dict, sections: dict, problems: Problems) -> dict:
    """One question: checked, with its expected numbers and sources resolved."""
    qid = q.get("id", "?")
    if set(q) - FIELDS:
        problems.add(qid, f"unknown fields {sorted(set(q) - FIELDS)}")
    for field in ("id", "category", "language", "question", "why", "expect"):
        if not q.get(field):
            problems.add(qid, f"missing {field}")
    category = q.get("category")
    if category not in PREFIX:
        problems.add(qid, f"unknown category {category!r}")
    elif not re.fullmatch(rf"{PREFIX[category]}\d\d", qid):
        problems.add(qid, f"a {category} id should look like {PREFIX[category]}01")
    if q.get("language") not in ("en", "de"):
        problems.add(qid, "language must be en or de")
    if q.get("expect") not in EXPECT.get(category, {"answer"}):
        problems.add(qid, f"expect {q.get('expect')!r} does not fit category {category!r}")

    numbers = [resolve_number(n, config, sections, qid, problems) for n in q.get("numbers", [])]
    srcs = [source(s, sections, qid, problems) for s in q.get("sources", [])]
    if category in ("text", "mixed") and not srcs:
        problems.add(qid, "a text or mixed question needs sources")
    if category in ("text", "mixed") and not (q.get("key_points") or numbers):
        problems.add(qid, "a text or mixed question needs key_points")

    # A trap only works if the data really does not have the answer.
    for ref in q.get("absent", []):
        if not REF.fullmatch(ref):
            problems.add(qid, f"absent value '{ref}' should look like NOW.revenue.2019")
        elif fact(config, ref) is not None:
            problems.add(qid, f"{ref} is in the database, so it is not a trap")
    if q.get("absent_company"):
        try:
            resolve_company(q["absent_company"], config)
            problems.add(qid, f"{q['absent_company']} is in scope, so it is not a trap")
        except ToolError:
            pass
    if q.get("absent_metric") in METRICS:
        problems.add(qid, f"{q['absent_metric']} is a metric in the database")
    if q.get("expect") == "not_available" and not (q.get("absent") or q.get("absent_metric")):
        problems.add(qid, "a not_available question needs absent or absent_metric")

    return {**q, "seed": bool(q.get("seed")), "numbers": [n for n in numbers if n],
            "sources": [s for s in srcs if s], "must_mention": q.get("must_mention", []),
            "key_points": q.get("key_points", [])}


def share(sizes: dict[str, float], total: int, rng: random.Random,
          caps: dict[str, int] | None = None) -> dict[str, int]:
    """Split `total` into whole numbers in proportion to `sizes` (largest remainder).

    Rounding each share on its own can give 19 or 21 instead of 20; this gives every
    group its whole part, then hands the rest to the largest fractions. Ties are
    broken in a seeded random order, so the result is the same on every run.
    """
    whole = sum(sizes.values())
    exact = {g: sizes[g] * total / whole if whole else 0 for g in sizes}
    out = {g: int(exact[g]) for g in sizes}
    tie = {g: rng.random() for g in sorted(sizes)}
    for g in sorted(sizes, key=lambda g: (-(exact[g] - out[g]), tie[g])):
        if sum(out.values()) == total:
            break
        if caps is None or out[g] < caps[g]:
            out[g] += 1
    return out


def assign_split(questions: list[dict], n_test: int, seed: int) -> None:
    """Hold back n_test questions as the test set, a fair share of every kind.

    1. Each category gets its share of the test questions (e.g. text 12 of 60 -> 4 of 20).
    2. The German questions get their share of the test set too (12 of 60 -> 4 of 20),
       spread over the categories in proportion to their German questions and test seats.
    3. Within a category, German and English questions are each shuffled with the seed
       and the first ones go to test.
    The same seed and the same ids always give the same split.
    """
    rng = random.Random(seed)
    groups: dict[str, dict[str, list[str]]] = defaultdict(lambda: {"de": [], "en": []})
    for q in questions:
        groups[q["category"]][q["language"]].append(q["id"])
    categories = sorted(groups)
    size = {c: len(groups[c]["de"]) + len(groups[c]["en"]) for c in categories}
    quota = share({c: float(size[c]) for c in categories}, n_test, rng)
    n_german = sum(len(groups[c]["de"]) for c in categories)
    german_quota = share({c: quota[c] * len(groups[c]["de"]) / size[c] for c in categories},
                         round(n_german * n_test / len(questions)), rng,
                         caps={c: min(quota[c], len(groups[c]["de"])) for c in categories})
    test = set()
    for c in categories:
        for language, k in (("de", german_quota[c]), ("en", quota[c] - german_quota[c])):
            ids = sorted(groups[c][language])
            rng.shuffle(ids)
            test.update(ids[:k])
    for q in questions:
        q["split"] = "test" if q["id"] in test else "dev"


# ---------- the review file ----------

def expected_short(q: dict) -> str:
    if q["expect"] != "answer":
        return {"not_available": "says the data does not have it", "not_covered": "says it is not covered",
                "decline": "declines; may offer reported facts"}[q["expect"]]
    shown = [n["display"] for n in q["numbers"] if n["required"]]
    if q["key_points"]:
        shown.append(f"{len(q['key_points'])} key points")
    return ", ".join(shown)


def review(questions: list[dict], config: dict) -> str:
    ev = config["evaluation"]
    counts = Counter((q["category"], q["split"]) for q in questions)
    lines = [
        "# Stage 5 question set: for review",
        "",
        "Built by `scripts/build_questions.py` from `evals/questions.yaml`. Do not edit this file:",
        "edit `questions.yaml` and run the script again. Every expected number below was worked",
        "out from the database by the script, with the same calculator the assistant uses.",
        "",
        f"{len(questions)} questions · {sum(q['language'] == 'de' for q in questions)} in German · "
        f"{sum(q['seed'] for q in questions)} written by you (seed) · "
        f"split seed {ev['split_seed']}",
        "",
        "| category | dev | test | total |",
        "|---|---:|---:|---:|",
    ]
    for c in PREFIX:
        lines.append(f"| {c} | {counts[(c, 'dev')]} | {counts[(c, 'test')]} | "
                     f"{counts[(c, 'dev')] + counts[(c, 'test')]} |")
    dev = [q for q in questions if q["split"] == "dev"]
    test = [q for q in questions if q["split"] == "test"]
    lines += [f"| **all** | **{len(dev)}** | **{len(test)}** | **{len(questions)}** |", "",
              f"German questions: {sum(q['language'] == 'de' for q in dev)} dev, "
              f"{sum(q['language'] == 'de' for q in test)} test. "
              f"Seeds: {sum(q['seed'] for q in dev)} dev, {sum(q['seed'] for q in test)} test.", ""]

    lines += ["## Overview", "", "| id | split | lang | question | expected |", "|---|---|---|---|---|"]
    for q in questions:
        mark = " (seed)" if q["seed"] else ""
        lines.append(f"| {q['id']}{mark} | {q['split']} | {q['language']} | {q['question']} | {expected_short(q)} |")

    lines += ["", "## Numbers to check by hand", "",
              "One value per lookup question. Open the filing, search for the line item, and",
              "compare. The filing is the latest one that reported the value; a value marked",
              "\"changed\" was first reported differently in an earlier filing.", "",
              "| id | value | line item | fiscal year ends | filing |", "|---|---|---|---|---|"]
    for q in questions:
        if q["category"] == "lookup":
            r = q["numbers"][0]["refs"][0]
            changed = f" (changed; {r['restated']})" if r["restated"] else ""
            lines.append(f"| {q['id']} | {r['display']}{changed} | {r['label']} | {r['fiscal_year_end']} | "
                         f"[{r['source_filing']}]({r['filing_url']}) |")

    lines += ["", "## All questions", ""]
    for q in questions:
        tags = " · ".join(x for x in (q["category"], q["language"], q["split"], "seed" if q["seed"] else "") if x)
        lines += [f"### {q['id']} · {tags}", "", f"**Question:** {q['question']}", "",
                  f"**Why{' (your note)' if q['seed'] else ''}:** {q['why']}", "",
                  f"**Expected:** {q['expect']}"]
        if q["numbers"]:
            lines += ["", "**Numbers:**"]
            for n in q["numbers"]:
                optional = " (optional)" if not n["required"] else ""
                also = f"; also accepted: {', '.join(map(str, n['also_accept']))}" if n["also_accept"] else ""
                if n["origin"] == "text":
                    lines.append(f"- {n['name']}{optional}: **{n['display']}** from the report text, "
                                 f"[{n['source']['label']}]({n['source']['url']}){also}")
                    continue
                lines.append(f"- {n['name']}{optional}: **{n['display']}**{also}")
                if len(n["refs"]) > 1 or n["refs"][0]["ref"] != n["expr"]:
                    lines.append(f"  - `{n['expr']}` = `{n['filled']}`")
                for r in n["refs"]:
                    changed = f"; changed, {r['restated']}" if r["restated"] else ""
                    lines.append(f"  - {r['ref']} = {r['display']}, year ending {r['fiscal_year_end']}, "
                                 f"[{r['source_filing']}]({r['filing_url']}){changed}")
        for title, field in (("Must mention", "must_mention"), ("Key points", "key_points")):
            if q[field]:
                lines += ["", f"**{title}:**"] + [f"- {x}" for x in q[field]]
        if q["sources"]:
            lines += ["", "**Sources:** " + ", ".join(f"[{s['label']}]({s['url']})" for s in q["sources"])]
        absent = q.get("absent", []) + [x for x in (q.get("absent_company"), q.get("absent_metric")) if x]
        if absent:
            lines += ["", f"**Checked to be missing from the data:** {', '.join(absent)}"]
        if q.get("notes"):
            lines += ["", f"**Notes:** {q['notes']}"]
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    config = load_config()
    ev, folder = config["evaluation"], Path(config["paths"]["evals_dir"])
    raw = yaml.safe_load((folder / ev["questions"]).read_text(encoding="utf-8"))["questions"]

    problems = Problems()
    sections = load_sections(config)
    questions = [check_question(q, config, sections, problems) for q in raw]
    for qid, n in Counter(q.get("id") for q in raw).items():
        if n > 1:
            problems.add(qid, f"id used {n} times")
    if problems:
        print(f"{len(problems)} problem(s) in {ev['questions']}:")
        print("\n".join(f"  {p}" for p in problems))
        sys.exit(1)

    assign_split(questions, ev["test_questions"], ev["split_seed"])
    gold = {"split_seed": ev["split_seed"], "questions": questions}
    (folder / "gold.json").write_text(json.dumps(gold, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (folder / "questions_review.md").write_text(review(questions, config), encoding="utf-8")

    counts = Counter(q["category"] for q in questions)
    split = Counter(q["split"] for q in questions)
    german = Counter(q["split"] for q in questions if q["language"] == "de")
    print(f"{len(questions)} questions, all checks passed.")
    print("  " + ", ".join(f"{c} {counts[c]}" for c in PREFIX))
    print(f"  split: dev {split['dev']}, test {split['test']} (German: dev {german['dev']}, test {german['test']})")
    print(f"  wrote {folder.name}/gold.json and {folder.name}/questions_review.md")


if __name__ == "__main__":
    main()

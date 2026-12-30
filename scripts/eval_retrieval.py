"""Measure how well search finds the right passage (Stage 3).

Run from the project folder (after scripts/build_index.py):
    .venv/bin/python scripts/eval_retrieval.py --check   # validate questions, assign the split
    .venv/bin/python scripts/eval_retrieval.py           # measure on the development questions
    .venv/bin/python scripts/eval_retrieval.py --test    # Stage 5, once: the kept setting on the test questions

Questions are in evals/retrieval_questions.csv. Each names the company, the
fiscal year (empty = the company's latest year), the section(s) that answer it,
and an evidence phrase copied from the report.

A question is a hit at k when one of the top k chunks is from the right company,
fiscal year and section AND contains the evidence phrase. Hit rate@k is the
share of questions that are hits.

The test questions are kept for one final measurement in Stage 5 (--test), which runs
only the setting the assistant uses, so that no choice can be tuned to them.

Filters: "none" searches all chunks; "auto" uses the company and year named in
the question; "auto+latest" also searches only the newest report when no year
is named. Each setting is passed explicitly, so config.yaml does not change the
result.
"""

from __future__ import annotations

import argparse
import csv
import random
from collections import defaultdict
from pathlib import Path

from analyst.config import PROJECT_ROOT, load_config
from analyst.search import METHODS, load_index, search

QUESTIONS_PATH = PROJECT_ROOT / "evals" / "retrieval_questions.csv"
SPLIT_SEED = 20261209
TEST_SHARE = 1 / 3
# (method, filters) combinations to measure; the last one is the newest-report experiment.
CONFIGS = [(m, f) for m in METHODS for f in ("none", "auto")] + [("hybrid", "auto+latest")]
KEPT = [("hybrid", "auto+latest")]  # what config.yaml uses; the only setting run on the test questions
FILTER_ARGS = {
    "none": {"use_filters": False},
    "auto": {"use_filters": True, "latest_year": False},
    "auto+latest": {"use_filters": True, "latest_year": True},
}


def load_questions(path: Path = QUESTIONS_PATH) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _norm(text: str) -> str:
    return " ".join(text.split()).lower()


def expected_year(question: dict, latest: dict[str, int]) -> int:
    """The fiscal year a question is about: the one it names, else the company's latest."""
    return int(question["fiscal_year"]) if question["fiscal_year"] else latest[question["company"]]


def is_hit(chunk: dict, question: dict, year: int) -> bool:
    """Right company, right fiscal year, right section, and contains the evidence phrase."""
    return (
        chunk["ticker"] == question["company"]
        and chunk["fiscal_year"] == year
        and chunk["section_id"] in question["sections"].split(";")
        and _norm(question["evidence"]) in _norm(chunk["text"])
    )


def assign_split(questions: list[dict]) -> None:
    """Give every question "dev" or "test", once, with a fixed random seed.

    A German question and its English original (same "pair") always go together,
    and pairs and single questions are split separately so both parts get some.
    """
    groups: dict[str, list[dict]] = defaultdict(list)
    for q in questions:
        groups[q["pair"] or q["id"]].append(q)
    rng = random.Random(SPLIT_SEED)
    for paired in (True, False):
        keys = sorted(k for k, g in groups.items() if (len(g) > 1) == paired)
        rng.shuffle(keys)
        n_test = round(len(keys) * TEST_SHARE)
        for i, key in enumerate(keys):
            for q in groups[key]:
                q["split"] = "test" if i < n_test else "dev"


def check(questions: list[dict], chunks: list[dict], latest: dict[str, int]) -> bool:
    """Every evidence phrase must be in at least one chunk where it counts as a hit."""
    ok = True
    for q in questions:
        year = expected_year(q, latest)
        n_right = sum(is_hit(c, q, year) for c in chunks)
        n_anywhere = sum(_norm(q["evidence"]) in _norm(c["text"]) for c in chunks)
        status = "ok" if n_right else "NO MATCHING CHUNK"
        ok = ok and n_right > 0
        print(f"{q['id']} {q['split']:4} {q['language']} {q['company']:4} FY{year} {q['sections']:9} "
              f"evidence in {n_right} right chunk(s), {n_anywhere} chunk(s) overall  {status}")
    return ok


def first_hit_rank(results: list[dict], question: dict, year: int) -> int | None:
    for r in results:
        if is_hit(r["chunk"], question, year):
            return r["rank"]
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="validate the questions and assign the split")
    parser.add_argument("--test", action="store_true",
                        help="the held-back test questions, with the kept setting only (Stage 5)")
    args = parser.parse_args()

    config = load_config()
    settings = config["retrieval"]
    index = load_index(config["paths"]["index_dir"], settings["bm25_k1"], settings["bm25_b"])
    latest = index.latest
    questions = load_questions()

    if args.check:
        if any(not q["split"] for q in questions):
            assign_split(questions)
            with QUESTIONS_PATH.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=list(questions[0]))
                writer.writeheader()
                writer.writerows(questions)
            print(f"split assigned (seed {SPLIT_SEED}) and saved to {QUESTIONS_PATH.name}")
        ok = check(questions, index.chunks, latest)
        counts = defaultdict(int)
        for q in questions:
            counts[(q["split"], q["language"])] += 1
        print("\n" + ", ".join(f"{s}/{lang}: {n}" for (s, lang), n in sorted(counts.items())))
        raise SystemExit(0 if ok else 1)

    split, configs = ("test", KEPT) if args.test else ("dev", CONFIGS)
    chosen = [q for q in questions if q["split"] == split]
    if not chosen:
        raise SystemExit("No questions in this split: run with --check first.")
    rows = []
    for method, filters in configs:
        for q in chosen:
            year = expected_year(q, latest)
            results = search(q["question"], config, method=method, k=50, **FILTER_ARGS[filters])
            rank = first_hit_rank(results, q, year)
            rows.append({"method": method, "filters": filters,
                         "id": q["id"], "language": q["language"], "first_hit_rank": rank or "",
                         "hit_at_3": int(bool(rank and rank <= 3)), "hit_at_5": int(bool(rank and rank <= 5))})

    out = config["paths"]["results_dir"] / f"stage3_retrieval_{split}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    n = {lang: sum(q["language"] == lang for q in chosen) for lang in ("en", "de")}
    print(f"{split.capitalize()} questions: {len(chosen)} ({n['en']} English, {n['de']} German)\n")
    print("| Method | Filters | Hit@3 all | Hit@5 all | Hit@5 English | Hit@5 German |")
    print("|---|---|---|---|---|---|")
    for method, filters in configs:
        mine = [r for r in rows if r["method"] == method and r["filters"] == filters]

        def rate(key: str, lang: str | None = None) -> str:
            sel = [r[key] for r in mine if lang is None or r["language"] == lang]
            return f"{sum(sel)}/{len(sel)} ({100 * sum(sel) / len(sel):.0f}%)"

        print(f"| {method} | {filters} | {rate('hit_at_3')} | {rate('hit_at_5')} | "
              f"{rate('hit_at_5', 'en')} | {rate('hit_at_5', 'de')} |")
    print(f"\nper question -> {out}")


if __name__ == "__main__":
    main()

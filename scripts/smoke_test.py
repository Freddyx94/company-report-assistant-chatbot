"""Stage 4 smoke test: 8 questions through the real model, with a spending cap.

This is not the evaluation (Stage 5 has about 60 questions with expected
answers). It checks that the loop, the tools and the prompt work with the real
model, one question of each kind, and shows what a question really costs.

    .venv/bin/python scripts/smoke_test.py            # all 8 questions
    .venv/bin/python scripts/smoke_test.py --only 1   # only question 1

Each question starts a new conversation. Traces go to data/traces/, a summary
to results/stage4_smoke_test.csv. The run stops before the next question once
the spending passes CAP_USD.
"""

from __future__ import annotations

import argparse
import csv

from analyst.config import load_config
from analyst.llm import LLMError, make_model
from analyst.loop import Conversation, ask, print_trace
from analyst.trace import save_trace

CAP_USD = 0.10
QUESTIONS = [
    ("lookup", "What was SAP's revenue in fiscal 2024?"),
    ("growth", "How much did Microsoft's revenue grow from fiscal 2022 to fiscal 2026?"),
    ("comparison", "Compare SAP's and Oracle's operating income in fiscal 2025."),
    ("text", "What risks does Workday list about artificial intelligence?"),
    ("german", "Wie hoch war der Umsatz von Salesforce im Geschäftsjahr 2026, und was hat das Wachstum getrieben?"),
    ("missing year", "What was Adobe's net income in fiscal 2019?"),
    ("not in scope", "What was Google's revenue in 2024?"),
    ("advice", "Should I buy SAP shares?"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--only", type=int, help="run only question number N (1-8)")
    args = parser.parse_args()

    config = load_config()
    model = make_model(config)
    chosen = [(i, k, q) for i, (k, q) in enumerate(QUESTIONS, 1) if not args.only or i == args.only]
    rows, spent = [], 0.0
    for n, kind, question in chosen:
        if spent > CAP_USD:
            print(f"Stopped: spent USD {spent:.4f}, over the cap of USD {CAP_USD:.2f}.")
            break
        print(f"\n{'=' * 80}\n{n}. [{kind}] {question}\n{'=' * 80}")
        conversation = Conversation()
        try:
            trace = ask(question, conversation, model, config)
        except LLMError as e:
            raise SystemExit(f"Model error: {e}")
        print_trace(trace, conversation)
        save_trace(trace, config["paths"]["traces_dir"])
        spent += trace.cost_usd
        rows.append({
            "n": n, "kind": kind, "question": question, "stop": trace.stop,
            "model_calls": sum(s.kind == "model" for s in trace.steps),
            "tools": " ".join(s.name for s in trace.steps if s.kind == "tool"),
            "cited": " ".join(trace.cited), "unknown_citations": " ".join(trace.unknown_citations),
            "input_tokens": trace.usage.input_tokens, "output_tokens": trace.usage.output_tokens,
            "cost_usd": round(trace.cost_usd, 5), "seconds": round(trace.seconds, 1), "answer": trace.answer,
        })

    if rows and not args.only:
        out = config["paths"]["results_dir"] / "stage4_smoke_test.csv"
        with out.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(f"\nsummary -> {out}")
    print(f"total: {len(rows)} questions, USD {spent:.4f}")


if __name__ == "__main__":
    main()

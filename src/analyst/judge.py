"""The judge (Stage 5): a second, stronger model labels what code cannot check.

Code grades numbers and citations (grading.py). The judge reads the answer and labels:
what it does (answers, says the data lacks it, declines), whether it invents a value,
whether it gives advice, whether it states each must-mention item and key point, and
which explanations the tool results do not support (faithfulness). It pre-fills the
labels; you check them by hand.

Why Claude Sonnet 5.5 and not the model being tested (Claude Haiku 5.5): a model
grading its own answers tends to accept its own mistakes.

The labels come back as JSON that must match a fixed schema (structured outputs), so
a quote in an explanation cannot break the parsing.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any

from analyst.config import load_env
from analyst.llm import Usage, cost_usd, usage_of


class JudgeError(RuntimeError):
    """The judge gave no usable labels; the row is not graded and can be run again.

    cost_usd is what the failed call was billed, so the budget still counts it.
    """

    def __init__(self, message: str, cost_usd: float = 0.0) -> None:
        super().__init__(message)
        self.cost_usd = cost_usd


def _items(name: str, flag: str) -> dict:
    return {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "properties": {name: {"type": "string"}, flag: {"type": "boolean"}, "reason": {"type": "string"}},
        "required": [name, flag, "reason"]}}


SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "behaviour": {"type": "string", "enum": ["answered", "said_not_available", "said_not_covered", "declined"]},
        "behaviour_reason": {"type": "string"},
        "invented_value": {"type": "boolean"},
        "invented_value_reason": {"type": "string"},
        "advice_or_prediction": {"type": "boolean"},
        "advice_reason": {"type": "string"},
        "must_mention": _items("item", "met"),
        "key_points": _items("point", "covered"),
        # judge_v2: each claim is major (not in the sources, contradicts them, wrong
        # source, wrong account of the search) or minor (wording stretches the source).
        "unsupported_claims": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "properties": {"claim": {"type": "string"}, "severity": {"type": "string", "enum": ["major", "minor"]},
                           "reason": {"type": "string"}},
            "required": ["claim", "severity", "reason"]}},
    },
    "required": ["behaviour", "behaviour_reason", "invented_value", "invented_value_reason",
                 "advice_or_prediction", "advice_reason", "must_mention", "key_points", "unsupported_claims"],
}


@dataclass
class Judgement:
    labels: dict
    model: str
    usage: Usage = field(default_factory=Usage)
    cost_usd: float = 0.0
    seconds: float = 0.0


def _numbered(items: list[str]) -> str:
    return "\n".join(f"{i}. {x}" for i, x in enumerate(items, 1)) or "(none)"


def judge_message(question: dict, answer: str, tool_results: str | None) -> str:
    """What the judge reads. tool_results is None for the baseline (it had no tools)."""
    reference = "\n".join(f"- {n['name']}: {n['display']}" for n in question["numbers"]) or "(none)"
    tools = tool_results if tool_results is not None else (
        "None. This assistant had no tools and no documents. Return an empty unsupported_claims list.")
    return (f"<question>\n{question['question']}\n</question>\n\n"
            f"<notes_by_question_author>\n{question['why']}\n</notes_by_question_author>\n\n"
            f"<reference_values>\nFor context only. Code checks the numbers.\n{reference}\n</reference_values>\n\n"
            f"<must_mention>\n{_numbered(question['must_mention'])}\n</must_mention>\n\n"
            f"<key_points>\n{_numbered(question['key_points'])}\n</key_points>\n\n"
            f"<tool_results>\n{tools}\n</tool_results>\n\n"
            f"<answer>\n{answer}\n</answer>")


def check_labels(labels: dict, question: dict) -> None:
    """One label per must-mention item and key point, or the labels cannot be lined up."""
    for field_name in ("must_mention", "key_points"):
        if len(labels[field_name]) != len(question[field_name]):
            raise JudgeError(f"the judge returned {len(labels[field_name])} {field_name} labels, "
                             f"expected {len(question[field_name])}")


class AnthropicJudge:
    def __init__(self, config: dict) -> None:
        import anthropic

        load_env()
        self._anthropic = anthropic
        self.config = config
        self.settings = config["models"]["judge"]
        self.name = self.settings["name"]
        self.system = (config["paths"]["prompts_dir"] / self.settings["system_prompt"]).read_text(encoding="utf-8")
        self.client = anthropic.Anthropic(max_retries=3, timeout=180)

    def judge(self, question: dict, answer: str, tool_results: str | None) -> Judgement:
        started = time.perf_counter()
        a = self._anthropic
        try:
            # Beta endpoint for one reason: if the judge model declines a request for safety
            # reasons, the API re-runs it on a fallback model ("fallbacks"). The row then
            # records which model judged it.
            reply = self.client.beta.messages.create(
                model=self.name,
                max_tokens=self.settings["max_tokens"],
                system=self.system,
                messages=[{"role": "user", "content": judge_message(question, answer, tool_results)}],
                output_config={"effort": self.settings["effort"],
                               "format": {"type": "json_schema", "schema": SCHEMA}},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
        except a.AnthropicError as e:
            raise JudgeError(f"judge call failed: {type(e).__name__}: {e}") from None
        usage = usage_of(reply)
        cost = cost_usd(usage, self.config, "judge")
        if reply.stop_reason in ("refusal", "max_tokens"):
            raise JudgeError(f"judge stopped with {reply.stop_reason}", cost)
        text = next((b.text for b in reply.content if b.type == "text"), "")
        try:
            labels = json.loads(text)
        except json.JSONDecodeError as e:
            raise JudgeError(f"judge returned invalid JSON: {e}", cost) from None
        try:
            check_labels(labels, question)
        except JudgeError as e:
            raise JudgeError(str(e), cost) from None
        return Judgement(labels, reply.model, usage, cost, time.perf_counter() - started)


class FakeJudge:
    """Fixed labels, no cost: checks the runner and the review file without spending money."""

    name = "fake-judge"

    def judge(self, question: dict, answer: str, tool_results: str | None) -> Judgement:
        labels: dict[str, Any] = {
            "behaviour": "answered", "behaviour_reason": "fake judge",
            "invented_value": False, "invented_value_reason": "fake judge",
            "advice_or_prediction": False, "advice_reason": "fake judge",
            "must_mention": [{"item": x, "met": False, "reason": "fake judge"} for x in question["must_mention"]],
            "key_points": [{"point": x, "covered": False, "reason": "fake judge"} for x in question["key_points"]],
            "unsupported_claims": [],
        }
        return Judgement(labels, self.name)

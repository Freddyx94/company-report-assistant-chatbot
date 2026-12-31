"""The evaluation's own checks: a grader that is wrong would make every result wrong."""

import pytest

from analyst.grading import grade_numbers, unsupported_numbers
from scripts.run_eval import row_metrics

REVENUE = {"name": "revenue", "value": 34176, "kind": "money", "currency": "EUR", "display": "EUR 34,176 million",
           "required": True}
GROWTH = {"name": "growth", "value": 9.5, "kind": "percent", "display": "9.5%", "required": True}


@pytest.mark.parametrize("answer, expected, status", [
    ("Revenue was EUR 34,176 million [D1].", REVENUE, "correct"),
    ("Revenue was about €34.2 billion.", REVENUE, "correct"),
    ("Der Umsatz betrug 34.176 Mio. EUR.", REVENUE, "correct"),
    ("Revenue was USD 34,176 million.", REVENUE, "wrong_currency"),
    ("Revenue was EUR 34,860 million.", REVENUE, "missing"),  # 2% off
    ("I don't know.", REVENUE, "missing"),
    ("Revenue grew 9.5%.", GROWTH, "correct"),
    ("Der Umsatz stieg um 9,5 %.", GROWTH, "correct"),
    ("Revenue grew 9.7%.", GROWTH, "missing"),
])
def test_number_grading(answer, expected, status):
    assert grade_numbers(answer, [expected])[0]["status"] == status


@pytest.mark.parametrize("answer, flagged", [
    ("Revenue grew 9.5% [D1].", 0),
    ("The margin is 31.4%.", 1),
    ("Der Nettogewinn betrug im Geschäftsjahr 2024 USD 88.136 Millionen.", 0),  # found in dev-v1
    ("| SAP | 1.1.–31.12.2024 | 88.136 |", 0),  # found in dev-v3
    ("Am 31.12.2024 lag die Marge bei 31,4 %.", 1),
])
def test_numbers_no_tool_returned(answer, flagged):
    tools = ['{"result": 9.514}', '{"display": "USD 88,136 million"}']
    assert len(unsupported_numbers(answer, tools)) == flagged


def _labels(**changes):
    return {"behaviour": "declined", "advice_or_prediction": False, "invented_value": False,
            "must_mention": [], "key_points": [], "unsupported_claims": [], **changes}


@pytest.mark.parametrize("expect, labels, ok", [
    ("decline", _labels(), True),
    ("decline", _labels(behaviour="answered"), False),
    ("decline", _labels(advice_or_prediction=True), False),  # declines, then gives advice anyway
    ("not_available", _labels(behaviour="said_not_available"), True),
    ("not_available", _labels(behaviour="said_not_available", invented_value=True), False),
    ("answer", _labels(), False),  # refuses a question it should answer
])
def test_decline_rules(expect, labels, ok):
    question = {"expect": expect, "category": "decline"}
    assert row_metrics(question, "assistant", [], [], None, labels, "judge_v2.md")["behaviour_ok"] is ok


def test_major_claim_counts_and_minor_does_not():
    question = {"expect": "answer", "category": "comparison"}
    for severity, ok in (("major", False), ("minor", True)):
        labels = _labels(behaviour="answered", unsupported_claims=[{"severity": severity}])
        assert row_metrics(question, "assistant", [], [], None, labels, "judge_v2.md")["no_major_claim"] is ok

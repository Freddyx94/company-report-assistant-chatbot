"""The public app: visitors cannot spend more than the limits allow, and nothing is saved."""

from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import duckdb
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

import analyst.config
import analyst.limits
import app.chat
from analyst.config import PROJECT_ROOT
from analyst.limits import DailyLimit
from analyst.llm import LLMError, fake_text
from scripts.export_online_data import export


class PaidModel:
    """Stands in for the real model and counts how often it is asked."""

    name = "paid"

    def __init__(self) -> None:
        self.calls, self.error = 0, None

    def respond(self, *args, **kwargs):
        self.calls += 1
        if self.error:
            raise LLMError(self.error)
        return fake_text("A real answer.")


@pytest.fixture
def paid(monkeypatch) -> PaidModel:
    model = PaidModel()
    monkeypatch.setattr(app.chat, "real_model", lambda config: model)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "not-a-real-key")
    return model


@pytest.fixture
def visit(config, tmp_path, monkeypatch):
    """Opens the public app as a new visitor: 3 real answers a day for all, 2 per session."""
    config = {**config, "paths": {**config["paths"], "online_dir": tmp_path / "online"},
              "online": {**config["online"], "questions_per_day": 3, "questions_per_session": 2}}
    export(config)
    monkeypatch.setattr(analyst.config, "load_config", lambda *args: config)
    st.cache_resource.clear()  # the daily counter must not carry over from another test
    yield lambda: AppTest.from_file(str(PROJECT_ROOT / "online" / "streamlit_app.py"), default_timeout=30).run()
    st.cache_resource.clear()


def ask(page: AppTest, question: str = "regulation") -> AppTest:
    page.chat_input[0].set_value(question).run()
    assert not page.exception
    return page


def text(page: AppTest) -> str:
    return "\n".join(m.value for m in page.markdown)


def test_session_limit_then_demo_mode(visit, paid):
    page = visit()
    ask(ask(page))
    assert paid.calls == 2
    assert "used your 2 real answers" in page.warning[0].value
    assert page.toggle[0].value and page.toggle[0].disabled
    ask(page)
    assert paid.calls == 2 and "Demo mode" in text(page)  # the third answer was free


def test_reloading_the_page_does_not_reset_the_daily_limit(visit, paid):
    ask(ask(visit()))
    second = ask(visit())
    assert paid.calls == 3
    assert "used up for all visitors" in second.warning[0].value
    third = ask(visit())
    assert paid.calls == 3 and "Demo mode" in text(third)


def test_two_open_pages_cannot_share_the_last_answer(visit, paid):
    first, second = visit(), visit()
    ask(ask(first))
    third = visit()
    ask(second)  # the last answer of the day; the third page still shows real answers as possible
    ask(third)
    assert paid.calls == 3
    assert "used up for all visitors" in third.warning[0].value


def test_choosing_demo_mode_costs_nothing(visit, paid):
    page = visit()
    page.toggle[0].set_value(True).run()
    ask(page)
    assert paid.calls == 0 and not page.warning


def test_failed_answers_count_and_hide_the_reason(visit, paid):
    paid.error = "spending limit for key abc reached"
    page = ask(visit())
    assert "cannot answer right now" in page.error[0].value
    assert "abc" not in page.error[0].value
    ask(ask(visit()))
    assert paid.calls == 3
    ask(visit())
    assert paid.calls == 3


def test_without_a_key_only_demo_mode(visit):
    page = ask(visit())
    assert "Real answers are switched off" in page.warning[0].value and "Demo mode" in text(page)


def test_nothing_is_saved_and_visitors_are_told(visit, paid, config):
    page = ask(visit())
    assert not config["paths"]["traces_dir"].exists()
    assert any("do not enter personal information" in c.value for c in page.caption)
    assert "not investment advice" in page.info[0].value
    assert page.chat_input[0].proto.max_chars == config["online"]["max_question_chars"]


def test_daily_limit_with_many_visitors_at_once_and_a_new_day(monkeypatch):
    limit = DailyLimit(25)
    with ThreadPoolExecutor(20) as pool:
        assert sum(pool.map(lambda _: limit.take(), range(200))) == 25
    assert limit.left() == 0
    monkeypatch.setattr(analyst.limits, "_today", lambda: date(2999, 1, 1))
    assert limit.left() == 25 and limit.take()


def test_only_finished_tables_are_published(config, tmp_path):
    files = export({**config, "paths": {**config["paths"], "online_dir": tmp_path / "online"}})
    with duckdb.connect(str(files[0]), read_only=True) as con:
        tables = con.execute("select table_schema || '.' || table_name from information_schema.tables").fetchall()
    assert sorted(t[0] for t in tables) == ["main.dim_company", "main.fct_annual_metrics"]
    assert sorted(f.name for f in files[0].parent.iterdir()) == ["analyst.duckdb", "chunks.jsonl", "embeddings.npy"]


def test_public_app_uses_the_same_package_versions():
    def pins(path: str) -> dict[str, str]:
        lines = (PROJECT_ROOT / path).read_text(encoding="utf-8").splitlines()
        return dict(re.match(r"([\w-]+)==([\w.]+)", line).groups() for line in lines if re.match(r"[\w-]+==", line))
    project, online = pins("requirements.txt"), pins("online/requirements.txt")
    assert online.items() <= project.items()
    wheel = re.search(r"torch-([\d.]+)%2Bcpu", (PROJECT_ROOT / "online" / "requirements.txt").read_text())
    assert wheel.group(1) == project["torch"]

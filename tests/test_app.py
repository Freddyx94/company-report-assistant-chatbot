"""The chat app, run by Streamlit's own test tool with the fake model (no browser, no cost)."""

from __future__ import annotations

import pytest
from streamlit.testing.v1 import AppTest

import analyst.config
from analyst.config import PROJECT_ROOT


@pytest.fixture
def app(config, monkeypatch) -> AppTest:
    config = {**config, "limits": {**config["limits"], "max_questions_per_session": 2}}
    monkeypatch.setattr(analyst.config, "load_config", lambda *args: config)
    return AppTest.from_file(str(PROJECT_ROOT / "app" / "chat.py"), default_timeout=30).run()


def text(app: AppTest) -> str:
    return "\n".join(m.value for m in app.markdown)


def test_start_page(app):
    assert not app.exception
    assert "not investment advice" in app.info[0].value
    assert app.toggle[0].value and app.toggle[0].disabled  # no API key: only the free demo mode
    assert sum(b.key is not None and b.key.startswith("example_") for b in app.button) == 4
    assert "Testcorp" in text(app)


def test_question_gets_an_answer_with_sources_and_steps(app, config):
    app.chat_input[0].set_value("artificial intelligence regulation").run()
    assert not app.exception
    assert "Demo mode" in text(app)
    assert "https://example.com/TST-2025" in text(app)  # the citation links to its source
    labels = [e.label for e in app.expander]
    assert any(label.startswith("Sources (") for label in labels)
    assert any(label.startswith("Steps (1 tool call") for label in labels)
    assert list(config["paths"]["traces_dir"].glob("*.jsonl"))  # the trace was saved


def test_example_button_asks_its_question(app, config):
    app.button(key="example_0").click().run()
    assert not app.exception
    assert config["app"]["examples"][0] in text(app)


def test_question_limit(app):
    for _ in range(2):
        app.chat_input[0].set_value("regulation").run()
    assert "limit of 2 questions" in app.warning[0].value
    assert app.chat_input[0].disabled

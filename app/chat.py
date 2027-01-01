"""Stage 4: the chat app.

Run:  .venv/bin/streamlit run app/chat.py --server.headless true
View: VS Code Command Palette (Cmd+Shift+P) -> "Simple Browser: Show" -> http://localhost:8501

online/streamlit_app.py runs the same page for the public, with stricter limits (public=True).

Every answer has two panels under it:
- Sources: what each cited id ([D1], [T2]) points to, with a link to the filing.
- Steps: every tool call the model made and what it got back, with time, tokens
  and cost. This is the trace, so you can see why an answer says what it says.
"""

from __future__ import annotations

import json
import os
import re

import streamlit as st

from analyst.citations import Source
from analyst.config import load_config, load_env
from analyst.embed import embed_query
from analyst.limits import DailyLimit
from analyst.llm import AnthropicModel, FakeModel, LLMError
from analyst.loop import Conversation, ask
from analyst.search import load_index
from analyst.tools import MONTHS, all_companies
from analyst.trace import Trace, save_trace

_CITATION = re.compile(r"\[([DT]\d+)\]")


@st.cache_resource(show_spinner="Loading the search index and the embedding model (first start only)...")
def warm_up(_config: dict) -> None:
    """Load the index and the embedding model once, so the first question is not slow.

    st.cache_resource keeps the result for all users and reruns; the leading
    underscore tells Streamlit not to try to hash the config.
    """
    settings = _config["retrieval"]
    load_index(_config["paths"]["index_dir"], settings["bm25_k1"], settings["bm25_b"])
    embed_query("warm up", _config)


@st.cache_resource
def real_model(_config: dict) -> AnthropicModel:
    """One API client for the whole app (it is safe to share between sessions)."""
    return AnthropicModel(_config)


@st.cache_resource
def daily_limit(per_day: int) -> DailyLimit:
    """One counter for all visitors of the public app."""
    return DailyLimit(per_day)


def why_demo_only(config: dict, public: bool, key: bool) -> str | None:
    """Why real answers are not possible right now, or None when they are."""
    if not key:
        return ("Real answers are switched off at the moment." if public else
                "No ANTHROPIC_API_KEY in .env, so only demo mode is available.")
    if public:
        online = config["online"]
        if st.session_state.paid >= online["questions_per_session"]:
            return f"You have used your {online['questions_per_session']} real answers for this session."
        if daily_limit(online["questions_per_day"]).left() <= 0:
            return "Today's real answers are used up for all visitors. They come back tomorrow."
    return None


def has_api_key() -> bool:
    load_env()
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def escape(text: str) -> str:
    """Streamlit reads $...$ as a math formula; "$399 million ... $3,709" would be garbled."""
    return text.replace("$", r"\$")


def with_links(answer: str, sources: dict[str, Source]) -> str:
    """Turn each [D1] into a link to its filing; mark ids no tool returned."""
    def link(m: re.Match) -> str:
        s = sources.get(m.group(1))
        return f"[{m.group(1)}]({s.url})" if s else f"**[{m.group(1)}?]**"
    return _CITATION.sub(link, escape(answer))


def render_sources(trace: Trace, sources: dict[str, Source]) -> None:
    cited = [sources[i] for i in trace.cited]
    if not cited:
        return
    with st.expander(f"Sources ({len(cited)})"):
        for s in cited:
            st.markdown(f"**[{s.id}]** [{escape(s.label)}]({s.url})")
            if s.kind == "data":
                st.caption(escape(s.detail))
            else:
                st.caption(escape(s.detail.replace("\n", " ")) + " ...")


def render_steps(trace: Trace) -> None:
    n_tools = sum(s.kind == "tool" for s in trace.steps)
    title = (f"Steps ({n_tools} tool call{'' if n_tools == 1 else 's'} · {trace.seconds:.1f} s · "
             f"USD {trace.cost_usd:.4f})")
    with st.expander(title):
        for i, s in enumerate(trace.steps, 1):
            if s.kind == "model":
                asked = ", ".join(f"`{c['tool']}`" for c in s.input) or "writes the answer"
                st.markdown(f"**{i}. Model** → {asked} · {s.seconds:.1f} s · "
                            f"{s.input_tokens:,} in / {s.output_tokens:,} out tokens")
            else:
                st.markdown(f"**{i}. Tool `{s.name}`**{' · returned an error' if s.is_error else ''} · {s.seconds:.2f} s")
                st.code(json.dumps(s.input, ensure_ascii=False), language="json")
                st.json(json.loads(s.output), expanded=False)
        st.caption(f"Model {trace.model} · prompt {trace.prompt} · stopped: {trace.stop}")


def render_turn(question: str, trace: Trace, conversation: Conversation) -> None:
    with st.chat_message("user"):
        st.markdown(escape(question))
    with st.chat_message("assistant"):
        st.markdown(with_links(trace.answer, conversation.sources.sources))
        if trace.unknown_citations:
            st.warning(f"This answer cites sources that no tool returned ({', '.join(trace.unknown_citations)}). "
                       "Treat those parts as unsupported.")
        render_sources(trace, conversation.sources.sources)
        render_steps(trace)


def render_sidebar(config: dict, blocked: str | None) -> bool:
    """Settings and context. Returns True when the fake (demo) model should answer.

    blocked: why only demo mode is possible, or None.
    """
    ss = st.session_state
    limit = config["limits"]["max_questions_per_session"]
    with st.sidebar:
        # The key changes with the state: Streamlit would otherwise keep the old switch position.
        demo = st.toggle("Demo mode: fake model, no cost", value=bool(blocked), disabled=bool(blocked),
                         key="demo_only" if blocked else "demo_choice",
                         help="The fake model does not understand questions; it only shows the search and the panels.")
        if blocked:
            st.caption(blocked)
        model = "fake (demo)" if demo else config["models"]["answer"]["name"]
        st.caption(f"Model: {model} · questions this session: {ss.asked} of {limit} · "
                   f"spent: USD {ss.spent:.4f}")
        if st.button("New conversation"):
            ss.conversation, ss.turns = Conversation(), []
            st.rerun()
        st.subheader("Companies covered")
        rows = ["| Company | Report | Standard | Currency | FY ends | Years |", "|---|---|---|---|---|---|"]
        for c in all_companies(config):
            rows.append(f"| {c['display_name']} | {c['form_type']} | {c['accounting_standard']} | {c['currency']} | "
                        f"{MONTHS[c['fiscal_year_end_month'] - 1]} | {c['first_fiscal_year']}–{c['latest_fiscal_year']} |")
        st.markdown("\n".join(rows))
        st.caption("Data: SEC EDGAR (XBRL company facts and the annual reports).")
    return demo


def main(config: dict, public: bool = False) -> None:
    """Draw the page. public: visitors ask at the owner's cost, so extra limits apply."""
    st.set_page_config(page_title=config["app"]["title"], layout="wide")
    ss = st.session_state
    ss.setdefault("conversation", Conversation())
    ss.setdefault("turns", [])  # (question, trace) pairs of this conversation
    ss.setdefault("asked", 0)  # questions this browser session; a new conversation does not reset it
    ss.setdefault("paid", 0)  # of these, questions the real model was asked
    ss.setdefault("spent", 0.0)

    warm_up(config)
    blocked = why_demo_only(config, public, has_api_key())
    demo = render_sidebar(config, blocked)
    st.title(config["app"]["title"])
    st.info(config["app"]["disclaimer"])
    if public:
        st.caption("Please do not enter personal information. This app does not save your questions; they are "
                   "sent to Anthropic, whose AI model writes the answers.")
        if blocked:
            st.warning(f"{blocked} You can still use the free demo mode, which only shows the search.")

    for question, trace in ss.turns:
        render_turn(question, trace, ss.conversation)

    clicked = None
    if not ss.turns:
        st.markdown("**Try an example:**")
        columns = st.columns(2)
        for i, example in enumerate(config["app"]["examples"]):
            if columns[i % 2].button(example, key=f"example_{i}"):
                clicked = example

    limit = config["limits"]["max_questions_per_session"]
    if ss.asked >= limit:
        st.warning(f"You have reached the limit of {limit} questions for this session.")
    typed = st.chat_input("Ask about a company's annual report (English or German)", disabled=ss.asked >= limit,
                          max_chars=config["online"]["max_question_chars"] if public else None)
    question = typed or clicked
    if not question or ss.asked >= limit:
        return
    if not demo:
        # Taken before the model is asked; another visitor may have used the last one just now.
        if public and not daily_limit(config["online"]["questions_per_day"]).take():
            st.rerun()
        ss.paid += 1

    with st.chat_message("user"):
        st.markdown(escape(question))
    with st.chat_message("assistant"):
        with st.spinner("Looking it up..."):
            try:
                model = FakeModel() if demo else real_model(config)
                trace = ask(question, ss.conversation, model, config)
            except LLMError as e:
                if public:  # the reason (key, spending limit) is for the owner's log, not for visitors
                    print(f"model error: {e}")
                    st.error("The assistant cannot answer right now; its monthly budget may be used up. "
                             "Demo mode in the side panel still works.")
                else:
                    st.error(str(e))
                return
    if not public:  # visitors' questions are not saved
        save_trace(trace, config["paths"]["traces_dir"])
    ss.turns.append((question, trace))
    ss.asked += 1
    ss.spent += trace.cost_usd
    st.rerun()  # draw the page again, now with the answer in the history


if __name__ == "__main__":
    main(load_config())

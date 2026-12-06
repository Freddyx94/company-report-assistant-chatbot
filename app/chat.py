"""Stage 0: a minimal chat page that echoes your message.

Why: it checks that Streamlit runs and that the preview works in VS Code
before any real logic exists. In Stage 4, `reply_to` is replaced by the
assistant; the rest of the page stays the same.
"""

from __future__ import annotations

import streamlit as st

from analyst.config import load_config


def reply_to(message: str) -> str:
    """Return the assistant's answer. For now it only repeats the message."""
    return f"You said: {message}"


def render_sidebar(config: dict) -> None:
    """List the companies from config.yaml, to show the settings are read."""
    with st.sidebar:
        st.subheader("Companies in scope")
        for company in config["companies"]:
            st.write(f"{company['name']} ({company['ticker']})")


def main() -> None:
    config = load_config()
    st.set_page_config(page_title=config["app"]["title"])
    st.title(config["app"]["title"])
    st.caption(config["app"]["disclaimer"])
    render_sidebar(config)

    # Streamlit runs this whole file again from top to bottom every time you
    # send a message. Normal variables are lost between runs; st.session_state
    # is kept, so the chat history is stored there.
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if question := st.chat_input("Ask about a company's annual report"):
        answer = reply_to(question)
        for role, text in (("user", question), ("assistant", answer)):
            st.session_state.messages.append({"role": role, "content": text})
            with st.chat_message(role):
                st.markdown(text)


main()

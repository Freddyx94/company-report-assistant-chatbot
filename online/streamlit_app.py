"""The public app: the same chat, with stricter limits (config.yaml, section "online").

Streamlit Community Cloud starts this file. Try it on your own computer with:
    .venv/bin/streamlit run online/streamlit_app.py --server.headless true

It is a separate file, not a setting, so the public app cannot run without its limits because
someone forgot to switch them on. The packages it needs are in online/requirements.txt.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT, ROOT / "src"):  # online, the project itself is not installed as a package
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from analyst.config import load_config  # noqa: E402
from app.chat import main  # noqa: E402


def key_from_secrets() -> None:
    """The API key is typed into Streamlit's Secrets page, never into the code."""
    try:
        key = st.secrets.get("ANTHROPIC_API_KEY")
    except FileNotFoundError:  # no secrets set: the app runs in demo mode
        return
    if key:
        os.environ["ANTHROPIC_API_KEY"] = key


def online_config(config: dict) -> dict:
    """The normal settings, but reading the small copy of the data in online/files/."""
    files = config["paths"]["online_dir"]
    return {**config, "paths": {**config["paths"], "duckdb": files / "analyst.duckdb", "index_dir": files}}


key_from_secrets()
main(online_config(load_config()), public=True)

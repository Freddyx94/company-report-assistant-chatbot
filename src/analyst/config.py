"""Load the project settings from config.yaml.

Why one loader: every part of the project (downloads, dbt, search, the app,
evaluation) reads the same file in the same way, so a setting is changed in
one place and paths work no matter which folder a command is started from.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

# src/analyst/config.py -> parents[2] is the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = PROJECT_ROOT / "config.yaml"
ENV_PATH = PROJECT_ROOT / ".env"


def load_env(path: Path = ENV_PATH) -> None:
    """Copy the KEY=value lines of .env into the environment (os.environ).

    Why: secrets (the API key, your SEC contact) must not be in code or in
    config.yaml, which are committed. They stay in .env, which git ignores.
    A value already set in the real environment wins, so a deployment can
    provide it another way. Empty values are skipped, so `ANTHROPIC_API_KEY=`
    does not count as "set". These few lines save adding the python-dotenv package.
    """
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip('"').strip("'")
        if value:
            os.environ.setdefault(key.strip(), value)


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    """Read config.yaml and return it as a dict.

    Entries under `paths:` become absolute paths, resolved against the folder
    that holds the config file. Without this, "data/raw" would point to a
    different place when Streamlit, pytest or a script starts in another folder.
    """
    with path.open(encoding="utf-8") as f:
        # safe_load only reads plain data; yaml.load could build Python objects.
        config: dict[str, Any] = yaml.safe_load(f)

    base = path.resolve().parent
    config["paths"] = {name: base / rel for name, rel in config["paths"].items()}
    return config

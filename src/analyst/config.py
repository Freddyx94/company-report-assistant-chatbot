"""Load the project settings from config.yaml.

Why one loader: every part of the project (downloads, dbt, search, the app,
evaluation) reads the same file in the same way, so a setting is changed in
one place and paths work no matter which folder a command is started from.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

# src/analyst/config.py -> parents[2] is the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = PROJECT_ROOT / "config.yaml"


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

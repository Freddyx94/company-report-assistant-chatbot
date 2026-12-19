"""A record of everything that happened while answering one question.

Why: when an answer is wrong, the trace shows where it went wrong. The model may
have asked for the wrong metric, a tool may have returned nothing, the search
may have found the wrong passage, or the model may have ignored a correct
result. The app shows the trace as the "steps" panel. The command line and the
evaluation save it to data/traces/, one JSON line per question.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from analyst.llm import Usage


@dataclass
class Step:
    kind: str  # "model" (one reply from the model) or "tool" (one tool call)
    name: str  # model name or tool name
    input: Any = None  # tool input; for a model step, the tool calls it asked for
    output: str = ""  # tool result (JSON text), or the model's text
    is_error: bool = False
    seconds: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class Trace:
    question: str
    model: str
    prompt: str  # file name of the system prompt version
    started_at: str
    steps: list[Step] = field(default_factory=list)
    answer: str = ""
    stop: str = ""  # end_turn, step_limit, max_tokens or refusal
    cited: list[str] = field(default_factory=list)  # source ids the answer cites
    unknown_citations: list[str] = field(default_factory=list)  # cited ids no tool returned
    usage: Usage = field(default_factory=Usage)
    cost_usd: float = 0.0
    seconds: float = 0.0


def save_trace(trace: Trace, directory: Path) -> Path:
    """Append the trace to data/traces/<date>.jsonl and return that path."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{trace.started_at[:10]}.jsonl"
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(trace), ensure_ascii=False, default=str) + "\n")
    return path

"""The one place that talks to a language model.

Two models with the same method, respond(system, messages, tools, tool_choice):
- AnthropicModel: Claude via the Anthropic API (model name in config.yaml). Costs money.
- FakeModel: scripted replies. No key, no cost, same every time. Used by tests,
  CI and the app's demo mode, so everything around the model can be checked for free.

A reply has .content (a list of blocks: "text", "tool_use", and "thinking" for
the real model), .stop_reason ("end_turn", "tool_use", "max_tokens", "refusal")
and .usage (token counts, which decide the cost).
"""

from __future__ import annotations

import itertools
import re
from dataclasses import dataclass, field
from typing import Any

from analyst.config import load_env


class LLMError(RuntimeError):
    """The model could not be called; the message is safe to show to the user."""


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0  # includes the model's hidden thinking
    cache_read_input_tokens: int = 0
    cache_creation_input_tokens: int = 0

    def add(self, other: Usage) -> None:
        self.input_tokens += other.input_tokens
        self.output_tokens += other.output_tokens
        self.cache_read_input_tokens += other.cache_read_input_tokens
        self.cache_creation_input_tokens += other.cache_creation_input_tokens


def usage_of(reply: Any) -> Usage:
    """Token counts of one reply (the API leaves cache fields empty when unused)."""
    u = reply.usage
    return Usage(u.input_tokens or 0, u.output_tokens or 0,
                 getattr(u, "cache_read_input_tokens", 0) or 0,
                 getattr(u, "cache_creation_input_tokens", 0) or 0)


def cost_usd(usage: Usage, config: dict, role: str = "answer") -> float:
    """Price of the tokens, from the per-million prices in config.yaml.

    role is "answer" (the assistant) or "judge" (the grading model in Stage 5).
    Cache reads cost 0.1x and cache writes 1.25x the input price (Anthropic's rates).
    """
    m = config["models"][role]
    return (usage.input_tokens * m["price_per_mtok_input"]
            + usage.cache_read_input_tokens * m["price_per_mtok_input"] * 0.1
            + usage.cache_creation_input_tokens * m["price_per_mtok_input"] * 1.25
            + usage.output_tokens * m["price_per_mtok_output"]) / 1_000_000


class AnthropicModel:
    """Claude through the official anthropic package."""

    def __init__(self, config: dict) -> None:
        try:
            import anthropic
        except ImportError:
            raise LLMError("The anthropic package is not installed (pip install -r requirements.txt).") from None
        load_env()  # ANTHROPIC_API_KEY from .env, if it is there
        self._anthropic = anthropic
        self.settings = config["models"]["answer"]
        self.max_tokens = config["limits"]["max_tokens_per_step"]
        self.name = self.settings["name"]
        try:
            # Finds the key in ANTHROPIC_API_KEY (or a login made with `ant auth login`).
            # The SDK retries short network and rate-limit errors twice by itself (with a
            # growing wait). The timeout ends one request that hangs; with the step limit
            # this also limits how long one question can take.
            self.client = anthropic.Anthropic(max_retries=2, timeout=config["limits"]["request_timeout_s"])
        except anthropic.AnthropicError as e:
            raise LLMError(f"No API credentials: set ANTHROPIC_API_KEY in .env ({e}).") from None

    def respond(self, system: str, messages: list[dict], tools: list[dict],
                tool_choice: dict | None = None) -> Any:
        kwargs: dict[str, Any] = {
            "model": self.name,
            "max_tokens": self.max_tokens,
            "system": system,
            "messages": messages,
            # Thinking is on by default for this model; effort sets how much it thinks.
            "output_config": {"effort": self.settings["effort"]},
        }
        if tools:  # the baseline in Stage 5 has none
            kwargs["tools"] = tools
        if tool_choice:
            kwargs["tool_choice"] = tool_choice
        a = self._anthropic
        try:
            return self.client.messages.create(**kwargs)
        except a.AuthenticationError:
            raise LLMError("The API key was not accepted. Check ANTHROPIC_API_KEY in .env.") from None
        except a.PermissionDeniedError:
            raise LLMError("The API key may not use this model.") from None
        except a.RateLimitError:
            raise LLMError("Too many requests or the spending limit is reached. Try again later.") from None
        except a.BadRequestError as e:
            raise LLMError(f"The API rejected the request: {e.message}") from None
        except a.APIStatusError as e:
            raise LLMError(f"The API returned an error ({e.status_code}). Try again later.") from None
        except a.APIConnectionError:
            raise LLMError("Could not reach the Anthropic API. Check the internet connection.") from None
        except a.AnthropicError as e:
            raise LLMError(f"Could not call the model: {e}") from None
        except TypeError as e:  # the SDK's way of saying it found no key at all
            if "authentication" not in str(e):
                raise
            raise LLMError("No API key found: set ANTHROPIC_API_KEY in .env and save the file.") from None


# ---------- the fake model ----------

@dataclass
class FakeBlock:
    type: str  # "text" or "tool_use"
    text: str = ""
    id: str = ""
    name: str = ""
    input: dict = field(default_factory=dict)


@dataclass
class FakeReply:
    content: list[FakeBlock]
    stop_reason: str
    usage: Usage = field(default_factory=Usage)


_ids = itertools.count(1)


def fake_text(text: str) -> FakeReply:
    return FakeReply([FakeBlock("text", text=text)], "end_turn")


def fake_tool_call(name: str, tool_input: dict) -> FakeReply:
    return FakeReply([FakeBlock("tool_use", id=f"fake_{next(_ids)}", name=name, input=tool_input)], "tool_use")


class FakeModel:
    """Scripted stand-in for the real model.

    With a script (a list of replies), it returns them in order: tests decide
    exactly which tools are "called". Without one, it runs a demo: it searches
    the reports with the question and lists the passages found, without
    understanding anything. Enough to see the loop, the steps and the sources work.
    """

    name = "fake"

    def __init__(self, script: list[FakeReply] | None = None) -> None:
        self.script = list(script) if script is not None else None
        self.received: list[list[dict]] = []  # the messages of each call, for tests

    def respond(self, system: str, messages: list[dict], tools: list[dict],
                tool_choice: dict | None = None) -> FakeReply:
        self.received.append(list(messages))
        if self.script is not None:
            if not self.script:
                raise LLMError("The fake model's script has no more replies.")
            return self.script.pop(0)
        last = messages[-1]["content"]
        if isinstance(last, str):  # a new question
            return fake_tool_call("search_reports", {"query": last, "company": None, "fiscal_year": None})
        found = [i for r in last if r.get("type") == "tool_result"
                 for i in re.findall(r'"source_id": "([DT]\d+)"', r["content"])]
        cites = " ".join(f"[{i}]" for i in found) or "none"
        return fake_text("**Demo mode: fake model, no API key, no cost.** It does not understand the "
                         f"question; it searched the reports with it and found these passages: {cites}")


def make_model(config: dict, fake: bool = False) -> AnthropicModel | FakeModel:
    return FakeModel() if fake else AnthropicModel(config)


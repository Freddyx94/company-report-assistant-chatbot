"""The tool-calling loop: how one question becomes an answer.

    1. Send the model the question, the system prompt and the tool descriptions.
    2. If it asks for tools, run them and send back the results. Repeat.
    3. When it answers in text, stop. Check that the answer cites only real sources.

The model never touches the database or the index itself: it can only ask, and
this code decides what runs. A step limit stops a model that keeps calling
tools. At the last step tools are switched off (tool_choice "none"), so it
must answer with what it has.

Try it:
    .venv/bin/python -m analyst.loop "What AI risks does Workday list?" --fake
"""

from __future__ import annotations

import argparse
import time
from dataclasses import dataclass, field
from datetime import datetime

from analyst.citations import SourceRegistry, check_citations
from analyst.config import load_config
from analyst.llm import AnthropicModel, FakeModel, LLMError, cost_usd, make_model, usage_of
from analyst.tools import in_scope_text, run_tool, tool_definitions
from analyst.trace import Step, Trace, save_trace

REFUSAL = ("I can't help with that request. I can answer questions about the reported figures "
           "and the annual report text of the companies in scope.")


@dataclass
class Conversation:
    """What carries over from one question to the next.

    history: earlier questions and final answers only (plain text). The tool
    calls behind an answer are not sent again: a follow-up such as "and in 2023?"
    needs the earlier answer, not its raw tool results, and this keeps each
    request small and cheap.
    sources: every source id handed out so far, so [D1] means the same thing
    in all answers.
    """

    history: list[dict] = field(default_factory=list)
    sources: SourceRegistry = field(default_factory=SourceRegistry)


def system_prompt(config: dict) -> str:
    """The versioned prompt file, with the companies in scope filled in."""
    text = (config["paths"]["prompts_dir"] / config["models"]["answer"]["system_prompt"]).read_text(encoding="utf-8")
    return text.replace("{companies}", in_scope_text(config))


def ask(question: str, conversation: Conversation, model: AnthropicModel | FakeModel, config: dict) -> Trace:
    """Answer one question with the tools; returns the trace (answer, steps, sources, cost)."""
    trace = Trace(question=question, model=model.name, prompt=config["models"]["answer"]["system_prompt"],
                  started_at=datetime.now().isoformat(timespec="seconds"))
    started = time.perf_counter()
    system, tools = system_prompt(config), tool_definitions()
    messages = [*conversation.history, {"role": "user", "content": question}]
    max_steps = config["limits"]["max_steps_per_question"]

    for step in range(1, max_steps + 1):
        last = step == max_steps
        t0 = time.perf_counter()
        reply = model.respond(system, messages, tools, tool_choice={"type": "none"} if last else None)
        usage = usage_of(reply)
        trace.usage.add(usage)
        text = "".join(b.text for b in reply.content if b.type == "text").strip()
        calls = [b for b in reply.content if b.type == "tool_use"]
        # The model that really answered (the API reports it), so a silent switch would show.
        served = getattr(reply, "model", model.name)
        trace.steps.append(Step("model", served, [{"tool": c.name, "input": c.input} for c in calls], text,
                                seconds=time.perf_counter() - t0, input_tokens=usage.input_tokens,
                                output_tokens=usage.output_tokens))

        if reply.stop_reason == "refusal":
            trace.answer, trace.stop = REFUSAL, "refusal"
            break
        if reply.stop_reason == "tool_use" and calls and not last:
            # The reply goes back unchanged (thinking blocks included), then all results in one message.
            messages.append({"role": "assistant", "content": reply.content})
            results = []
            for call in calls:
                t1 = time.perf_counter()
                output, is_error = run_tool(call.name, call.input, config, conversation.sources)
                trace.steps.append(Step("tool", call.name, call.input, output, is_error,
                                        seconds=time.perf_counter() - t1))
                results.append({"type": "tool_result", "tool_use_id": call.id, "content": output,
                                **({"is_error": True} if is_error else {})})
            messages.append({"role": "user", "content": results})
            continue
        trace.answer = text or ("I could not finish this answer within the step limit." if last else "(no answer)")
        if reply.stop_reason == "max_tokens":
            trace.answer += "\n\n(The answer was cut off at the length limit.)"
        trace.stop = "max_tokens" if reply.stop_reason == "max_tokens" else "step_limit" if last else "end_turn"
        break

    conversation.history += [{"role": "user", "content": question}, {"role": "assistant", "content": trace.answer}]
    cited, unknown = check_citations(trace.answer, conversation.sources)
    trace.cited, trace.unknown_citations = [s.id for s in cited], unknown
    trace.cost_usd = cost_usd(trace.usage, config)
    trace.seconds = time.perf_counter() - started
    return trace


def ask_without_tools(question: str, model: AnthropicModel | FakeModel, config: dict) -> Trace:
    """The Stage 5 baseline: the same model and the same rules, but no tools and no reports.

    It answers from what the model learned in training. Comparing it with ask()
    shows what the database, the search and the citations add.
    """
    trace = Trace(question=question, model=model.name, prompt=config["models"]["answer"]["baseline_prompt"],
                  started_at=datetime.now().isoformat(timespec="seconds"))
    started = time.perf_counter()
    text = (config["paths"]["prompts_dir"] / trace.prompt).read_text(encoding="utf-8")
    system = text.replace("{companies}", in_scope_text(config))
    reply = model.respond(system, [{"role": "user", "content": question}], [])
    usage = usage_of(reply)
    trace.usage.add(usage)
    answer = "".join(b.text for b in reply.content if b.type == "text").strip()
    trace.steps.append(Step("model", getattr(reply, "model", model.name), [], answer,
                            seconds=time.perf_counter() - started, input_tokens=usage.input_tokens,
                            output_tokens=usage.output_tokens))
    if reply.stop_reason == "refusal":
        trace.answer, trace.stop = REFUSAL, "refusal"
    else:
        trace.answer = answer or "(no answer)"
        trace.stop = "max_tokens" if reply.stop_reason == "max_tokens" else "end_turn"
    trace.cost_usd = cost_usd(trace.usage, config)
    trace.seconds = time.perf_counter() - started
    return trace


def print_trace(trace: Trace, conversation: Conversation) -> None:
    for i, s in enumerate(trace.steps, 1):
        if s.kind == "model":
            asked = ", ".join(c["tool"] for c in s.input) or "no tools, answers"
            print(f"{i:2}. model  -> {asked}   ({s.seconds:.1f} s, {s.input_tokens} in / {s.output_tokens} out tokens)")
        else:
            flag = "  ERROR" if s.is_error else ""
            print(f"{i:2}. tool   {s.name}({s.input}){flag}\n      -> {s.output[:200]}{'...' if len(s.output) > 200 else ''}")
    print(f"\nAnswer ({trace.stop}):\n{trace.answer}\n")
    for source_id in trace.cited:
        s = conversation.sources.sources[source_id]
        print(f"[{s.id}] {s.label}\n     {s.url}")
    if trace.unknown_citations:
        print(f"WARNING: cites sources no tool returned: {', '.join(trace.unknown_citations)}")
    print(f"\n{len(trace.steps)} steps, {trace.seconds:.1f} s, {trace.usage.input_tokens} input + "
          f"{trace.usage.output_tokens} output tokens, cost USD {trace.cost_usd:.4f}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask the assistant one question on the command line.")
    parser.add_argument("question")
    parser.add_argument("--fake", action="store_true", help="use the fake model (no API key, no cost)")
    args = parser.parse_args()
    config = load_config()
    conversation = Conversation()
    try:
        trace = ask(args.question, conversation, make_model(config, fake=args.fake), config)
    except LLMError as e:
        raise SystemExit(f"Model error: {e}")
    print_trace(trace, conversation)
    print(f"trace saved -> {save_trace(trace, config['paths']['traces_dir'])}")


if __name__ == "__main__":
    main()

"""Agent_Loop — the raw while loop behind every agent, as a class.

Plain words: ask → act → observe → repeat, until the decider says FINISH.
The decider is pluggable: plain Python (L0, no model) or the central provider (L1+).
Every turn prints: [agent] turn / thought / action / observation.
Guards: max_steps, and repeat-spin detection (same action 3x in a row stops the loop).
Full guardrails (permissions, budgets, sandbox) live in ../Agent_Harness/.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from AI_Tool_calling.tools import TOOL_SCHEMAS, dispatch  # noqa: E402
from shared.llm_provider import get_provider  # noqa: E402


@dataclass
class Action:
    kind: str                      # "call" | "finish"
    name: str = ""
    arguments: dict = field(default_factory=dict)
    thought: str = ""
    value: str = ""                # final answer when kind == "finish"


def python_decider_plan() -> object:
    """L0 decider: a fixed Python plan. Proves loop mechanics with no model involved."""
    plan = [
        Action(kind="call", name="add", arguments={"a": 20, "b": 22},
               thought="42 = 20 + 22; call add once."),
        Action(kind="finish", value="42", thought="observation says 42; task done."),
    ]
    counter = {"i": 0}

    def decider(history):
        action = plan[min(counter["i"], len(plan) - 1)]
        counter["i"] += 1
        return action

    return decider


def provider_decider(history):
    """L1+ decider: the central provider picks the next action from history."""
    messages = [{"role": "user", "content":
                 "You are an agent. Call a tool to make progress, or reply with the final "
                 "answer when done. History (JSON):\n" + json.dumps(history)}]
    result = get_provider().chat_with_tools(messages, tools=TOOL_SCHEMAS)
    if result.tool_calls:
        call = result.tool_calls[0]
        return Action(kind="call", name=call.name, arguments=call.arguments,
                      thought=result.content or "(tool call)")
    return Action(kind="finish", value=result.content, thought="(final answer)")


class AgentLoop:
    def __init__(self, decider=None, max_steps: int = 10):
        self.decider = decider or provider_decider
        self.max_steps = max_steps

    def run(self, task: str) -> str:
        print(f"[agent] task={task!r} max_steps={self.max_steps}")
        history = [{"task": task}]
        last_sig, spin = None, 0
        for turn in range(1, self.max_steps + 1):
            action = self.decider(history)
            print(f"[agent] turn {turn}: thought={action.thought!r} "
                  f"action={action.kind}({action.name} {action.arguments})")
            if action.kind == "finish":
                print(f"[agent] FINISH -> {action.value!r}")
                return action.value
            sig = (action.name, json.dumps(action.arguments, sort_keys=True))
            spin = spin + 1 if sig == last_sig else 0
            last_sig = sig
            if spin >= 2:  # same action 3 turns running
                msg = f"stopped: repeat-spin detected on {action.name}{action.arguments}"
                print(f"[agent] {msg}")
                return msg
            try:
                observation = str(dispatch(action.name, action.arguments))
            except Exception as e:  # errors are observations the decider can react to
                observation = f"ERROR: {e}"
            print(f"[agent] observation={observation!r}")
            history.append({"turn": turn, "action": f"{action.name}{action.arguments}",
                            "observation": observation})
        msg = f"stopped: max_steps={self.max_steps} reached without FINISH"
        print(f"[agent] {msg}")
        return msg


if __name__ == "__main__":
    print("== L0: python decider, no model ==")
    print(AgentLoop(decider=python_decider_plan()).run("make it 42 using add"))
    print("\n== spin guard demo ==")
    print(AgentLoop(decider=lambda h: Action(kind="call", name="add",
                                             arguments={"a": 1, "b": 1}, thought="again")).run("spin"))

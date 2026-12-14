"""LangGraph core: the Agent_Loop redrawn as state + nodes + edges.

Same anatomy as ../Agent_Loop, but the loop is now a graph you can checkpoint,
interrupt, and stream. Every node prints [graph] node + the state diff it made.
L0 uses a scripted decider (no model) so the graph mechanics run anywhere;
the provider node needs the endpoint (STUCK.md).
Run: .venv/bin/python LangGraph/graph_agent.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from AI_Tool_calling.tools import dispatch  # noqa: E402

from langgraph.graph import END, START, StateGraph  # noqa: E402


class AgentState(TypedDict, total=False):
    task: str
    step: int
    tool_name: str
    tool_args: dict
    observation: str
    answer: str
    done: bool


def plan_node(state: AgentState) -> dict:
    print(f"[graph] node=plan state_in={state}")
    return {"step": state.get("step", 0) + 1, "tool_name": "add", "tool_args": {"a": 20, "b": 22}}


def act_node(state: AgentState) -> dict:
    print(f"[graph] node=act step={state['step']} calling {state['tool_name']}{state['tool_args']}")
    result = dispatch(state["tool_name"], state["tool_args"])
    return {"observation": str(result)}


def check_node(state: AgentState) -> dict:
    print(f"[graph] node=check observation={state.get('observation')!r}")
    return {"done": state.get("observation") == "42"}


def finish_node(state: AgentState) -> dict:
    print("[graph] node=finish")
    return {"answer": f"Result is {state.get('observation')}", "done": True}


def route(state: AgentState) -> str:
    if state.get("done"):
        return "finish"
    if state.get("step", 0) >= 3:
        print("[graph] route=finish (step budget exhausted)")
        return "finish"
    print("[graph] route=plan (loop again — the cycle edges make possible)")
    return "plan"


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("plan", plan_node)
    g.add_node("act", act_node)
    g.add_node("check", check_node)
    g.add_node("finish", finish_node)
    g.add_edge(START, "plan")
    g.add_edge("plan", "act")
    g.add_edge("act", "check")
    g.add_conditional_edges("check", route, {"plan": "plan", "finish": "finish"})
    g.add_edge("finish", END)
    return g.compile()


if __name__ == "__main__":
    graph = build_graph()
    print("== run 1: invoke ==")
    final = graph.invoke({"task": "compute 20+22"})
    print("[graph] final state:", final)
    print("\n== run 2: stream (per-node updates) ==")
    for update in graph.stream({"task": "compute 20+22"}):
        print("[graph] stream update:", update)

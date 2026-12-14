"""AI_Tool_calling — L0 by hand first, then the provider's tool calling.

Plain words: the model does not run code. It *asks* your code to run a function,
by returning a structured tool call. Your code runs it and sends the result back.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.llm_provider import get_provider, ProviderNotConfigured  # noqa: E402


# --- the actual Python functions ("tools") ---------------------------------
_WEATHER = {"paris": "18C, light rain", "tokyo": "24C, clear", "london": "15C, cloudy"}


def get_weather(city: str) -> str:
    print(f"[tool] get_weather(city={city!r}) called")
    result = _WEATHER.get(city.lower(), f"no data for {city!r}")
    print(f"[tool] -> {result}")
    return result


def add(a: float, b: float) -> float:
    print(f"[tool] add(a={a!r}, b={b!r}) called")
    return a + b


TOOLS = {"get_weather": get_weather, "add": add}

TOOL_SCHEMAS = [
    {"type": "function", "function": {
        "name": "get_weather",
        "description": "Get current weather for a city. Use when the user asks about weather.",
        "parameters": {"type": "object",
                       "properties": {"city": {"type": "string", "description": "City name"}},
                       "required": ["city"]}}},
    {"type": "function", "function": {
        "name": "add",
        "description": "Add two numbers.",
        "parameters": {"type": "object",
                       "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
                       "required": ["a", "b"]}}},
]


def dispatch(name: str, arguments: dict):
    """Run a tool by name. This is the code your loop writes once, for every framework."""
    print(f"[dispatch] name={name} arguments={arguments}")
    if name not in TOOLS:
        raise KeyError(f"unknown tool {name!r}; known: {sorted(TOOLS)}")
    return TOOLS[name](**arguments)


# --- L0: by hand. Fake-model text in, parsed by you. No framework. ----------
def parse_by_hand(text: str) -> tuple[str, dict]:
    """Parse a hand-written model reply like: CALL get_weather {"city": "Paris"}"""
    print(f"[hand] raw model text: {text}")
    m = re.match(r'CALL\s+(\w+)\s+(\{.*\})', text.strip())
    if not m:
        raise ValueError(f"cannot parse tool call from: {text!r}")
    name, args = m.group(1), json.loads(m.group(2))
    print(f"[hand] parsed name={name} args={args}")
    return name, args


def run_by_hand(model_text: str) -> str:
    name, args = parse_by_hand(model_text)
    result = dispatch(name, args)
    print(f"[hand] result sent back to model: {result}")
    return str(result)


# --- L1+: through the central provider --------------------------------------
def run_with_model(user_text: str) -> str:
    provider = get_provider()
    messages = [{"role": "user", "content": user_text}]
    print(f"[model] sending messages={messages}")
    print(f"[model] offering tools={[t['function']['name'] for t in TOOL_SCHEMAS]}")
    result = provider.chat_with_tools(messages, tools=TOOL_SCHEMAS)
    print(f"[model] reply content={result.content!r} tool_calls={result.tool_calls}")
    if not result.tool_calls:
        return result.content
    answers = []
    for call in result.tool_calls:  # parallel calls: run each, collect each
        answers.append({"name": call.name, "result": dispatch(call.name, call.arguments)})
    follow_up = messages + [
        {"role": "assistant", "content": result.content or ""},
        {"role": "user", "content": f"Tool results: {json.dumps(answers)}. Answer the user now."},
    ]
    final = provider.chat(follow_up)
    print(f"[model] final answer: {final}")
    return final


if __name__ == "__main__":
    print("== L0: by hand, no model ==")
    print(run_by_hand('CALL get_weather {"city": "Paris"}'))
    print("\n== L1: via central provider (real model) ==")
    try:
        print(run_with_model("What is the weather in Tokyo?"))
    except ProviderNotConfigured as e:
        print(e)

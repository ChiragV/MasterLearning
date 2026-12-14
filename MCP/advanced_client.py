"""MCP advanced client: supplies the sampling + elicitation callbacks.

- sampling_callback: the CLIENT's model answers. Here it calls the central provider
  (real model). With LLM_STUB=on (central switch) replies are canned and labelled
  [stub] across the whole round trip — a wiring demo, not validation.
- elicitation_callback: the USER fills the form. Demo below uses a labelled scripted
  demo user answering "Paris" — plug in a real prompt()/input() for real use.
Run: .venv/bin/python MCP/advanced_client.py
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.llm_provider import get_provider  # noqa: E402

from mcp import ClientSession, StdioServerParameters  # noqa: E402
from mcp.client.stdio import stdio_client  # noqa: E402
from mcp.types import CreateMessageResult, ElicitResult, TextContent  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def log(*a):
    print("[advanced][client]", *a, flush=True)


async def sampling_callback(context, params):
    """Server asked OUR model to generate. params.messages carries the server's prompt."""
    texts = []
    for m in params.messages:
        c = m.content
        texts.append(c.text if hasattr(c, "text") else str(c))
    prompt = "\n".join(texts)
    log(f"sampling requested by server: {prompt[:120]!r} max_tokens={params.max_tokens}")
    reply = get_provider().chat([{"role": "user", "content": prompt}])
    log(f"sampling reply via provider: {reply[:120]!r}")
    return CreateMessageResult(content=TextContent(type="text", text=reply),
                               model="muse-ember-1.1", role="assistant")


async def elicitation_callback(context, params):
    """Server asked the USER for input. Demo user is scripted + labelled."""
    log(f"elicitation requested: message={params.message!r}")
    print("[advanced][client] DEMO USER (scripted): answering city=Paris")
    return ElicitResult(action="accept", content={"city": "Paris"})


async def main():
    params = StdioServerParameters(command=str(ROOT / ".venv/bin/python"),
                                   args=[str(ROOT / "MCP/advanced_server.py")])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write, sampling_callback=sampling_callback,
                                 elicitation_callback=elicitation_callback) as session:
            await session.initialize()
            log("initialized with sampling+elicitation callbacks")
            tools = await session.list_tools()
            log(f"tools: {[t.name for t in tools.tools]}")
            r1 = await session.call_tool("summarize_via_sampling", {"topic": "photosynthesis"})
            log(f"summarize_via_sampling -> {[c.text for c in r1.content if hasattr(c, 'text')]} is_error={getattr(r1, 'is_error', '?')}")
            r2 = await session.call_tool("weather_after_asking", {})
            log(f"weather_after_asking -> {[c.text for c in r2.content if hasattr(c, 'text')]} is_error={getattr(r2, 'is_error', '?')}")


if __name__ == "__main__":
    asyncio.run(main())

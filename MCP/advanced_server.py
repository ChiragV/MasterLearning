"""MCP advanced server: tools that use SAMPLING and ELICITATION (server-initiated).

- sampling:   server asks the CLIENT's model to generate text (ctx.session.create_message)
- elicitation: server asks the USER for missing input mid-task (ctx.session.elicit_form)
All logging to stderr ([server] + [advanced]) — stdout is the protocol channel.
Run: .venv/bin/python MCP/advanced_server.py   (stdio; spawned by advanced_client.py)
"""
from __future__ import annotations

import sys

from mcp.server.mcpserver.context import Context  # SDK v2 tool-context (injected, not in schema)
from mcp.server.mcpserver import MCPServer
from mcp.types import SamplingMessage, TextContent


def log(*a):
    print("[advanced][server]", *a, file=sys.stderr, flush=True)


server = MCPServer("masterlearning-mcp-advanced")


@server.tool()
async def summarize_via_sampling(ctx: Context, topic: str) -> str:
    """Ask the client's model (sampling) to summarise a topic. The server never calls a model itself."""
    log(f"tool summarize_via_sampling(topic={topic!r}): requesting sampling from client")
    result = await ctx.session.create_message(
        messages=[SamplingMessage(role="user", content=TextContent(type="text", text=f"Summarise in one sentence: {topic}"))],
        max_tokens=80,
    )
    text = result.content.text if hasattr(result.content, "text") else str(result.content)
    log(f"sampling result received: {text[:120]!r}")
    return text


@server.tool()
async def weather_after_asking(ctx: Context) -> str:
    """Elicit the missing slot (city) from the user, then answer."""
    log("tool weather_after_asking: eliciting city from user")
    result = await ctx.session.elicit_form(
        message="Which city do you want the weather for?",
        requested_schema={
            "type": "object",
            "properties": {"city": {"type": "string", "title": "City", "description": "e.g. Paris"}},
            "required": ["city"],
        },
    )
    log(f"elicit_form result action={getattr(result, 'action', '?')} content={getattr(result, 'content', None)}")
    if getattr(result, "action", None) != "accept":
        return f"user did not provide a city (action={getattr(result, 'action', '?')})"
    city = (result.content or {}).get("city", "")
    weather = {"paris": "18C, light rain", "tokyo": "24C, clear", "london": "15C, cloudy"}
    return f"{city}: {weather.get(str(city).lower(), 'no data')}"


if __name__ == "__main__":
    log("starting advanced MCP server (stdio)")
    server.run(transport="stdio")

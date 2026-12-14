"""MCP server class (SDK v2: MCPServer). Run directly:

    .venv/bin/python MCP/mcp_server.py            # stdio transport (default)
    .venv/bin/python MCP/mcp_server.py http       # streamable HTTP transport

CRITICAL stdio lesson: stdout IS the protocol channel. All logging goes to stderr,
or the client receives garbage instead of JSON-RPC. Every print here is stderr + [server].
Full method-by-method trace (ListToolsRequest/Response etc.): README.md in this folder.
"""
from __future__ import annotations

import sys

from mcp.server.mcpserver import MCPServer


def log(*args):
    print("[server]", *args, file=sys.stderr, flush=True)


# Plain implementations (also reused by fastapi_app.py's REST door).
_WEATHER = {"paris": "18C, light rain", "tokyo": "24C, clear", "london": "15C, cloudy"}


def get_weather_impl(city: str) -> str:
    log(f"tool get_weather(city={city!r}) called")
    result = _WEATHER.get(city.lower(), f"no data for {city!r}")
    log(f"tool get_weather -> {result}")
    return result


def add_impl(a: float, b: float) -> float:
    log(f"tool add(a={a!r}, b={b!r}) called")
    return a + b


def build_server() -> MCPServer:
    server = MCPServer("masterlearning-mcp")

    @server.tool()
    def get_weather(city: str) -> str:
        """Get current weather for a city."""
        return get_weather_impl(city)

    @server.tool()
    def add(a: float, b: float) -> float:
        """Add two numbers."""
        return add_impl(a, b)

    @server.resource("weather://cities")
    def cities() -> str:
        """List of cities with weather data (a resource: read by the app, not called by the model)."""
        log("resource weather://cities read")
        return "\n".join(sorted(_WEATHER))

    @server.prompt()
    def summarize_weather(city: str) -> str:
        """Prompt template: ask for a one-line weather summary for a city."""
        log(f"prompt summarize_weather(city={city!r}) rendered")
        return f"Summarise the current weather in {city} in one friendly sentence."

    log("registered tools=get_weather,add resource=weather://cities prompt=summarize_weather")
    return server


if __name__ == "__main__":
    transport = "streamable-http" if len(sys.argv) > 1 and sys.argv[1] == "http" else "stdio"
    log(f"starting transport={transport}")
    build_server().run(transport=transport)

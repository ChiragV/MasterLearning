"""MCP client class. Drives the server over stdio and prints every exchange.

Run: .venv/bin/python MCP/mcp_client.py
Trace markers: [client] = this side, [server] = server stderr (inherited, visible live).
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent


def log(*args):
    print("[client]", *args, flush=True)


class MCPClient:
    def __init__(self, server_cmd: list[str]):
        self.server_cmd = server_cmd
        self.session: ClientSession | None = None
        self._stack = None

    async def __aenter__(self):
        params = StdioServerParameters(command=self.server_cmd[0], args=self.server_cmd[1:])
        log(f"connecting (spawns subprocess): {self.server_cmd}")
        cm = await self._connect(params)
        self._stack = cm
        read, write = await cm.__aenter__()   # stdio_client yields (read, write) streams
        self.session = ClientSession(read, write)
        await self.session.__aenter__()
        log("connected; sending initialize handshake")
        result = await self.session.initialize()
        info = getattr(result, "server_info", None) or getattr(result, "serverInfo", None)
        proto = getattr(result, "protocol_version", None) or getattr(result, "protocolVersion", "?")
        log(f"initialize -> server={info.name if info else '?'} protocol={proto}")
        return self

    async def _connect(self, params):
        # stdio_client is an async context manager; wrap to keep it open for the session.
        return _StdioCtx(params)

    async def __aexit__(self, *exc):
        await self.session.__aexit__(*exc)
        await self._stack.__aexit__(*exc)
        log("closed")

    async def list_tools(self):
        log("sending ListToolsRequest")
        result = await self.session.list_tools()
        names = [t.name for t in result.tools]
        log(f"ListToolsResponse -> {len(names)} tools: {names}")
        for t in result.tools:
            schema = getattr(t, "input_schema", None) or getattr(t, "inputSchema", {})
            log(f"  tool {t.name}: schema props={list(schema.get('properties', {}))} required={schema.get('required')}")
        return result

    async def call_tool(self, name: str, arguments: dict):
        log(f"sending CallToolRequest name={name} arguments={arguments}")
        result = await self.session.call_tool(name, arguments)
        texts = [c.text for c in result.content if hasattr(c, "text")]
        is_err = getattr(result, "is_error", None)
        if is_err is None:
            is_err = getattr(result, "isError", "?")
        log(f"CallToolResult isError={is_err} content={texts}")
        return texts

    async def list_and_read_resources(self):
        log("sending ListResourcesRequest")
        resources = await self.session.list_resources()
        log(f"ListResourcesResponse -> {[str(r.uri) for r in resources.resources]}")
        for r in resources.resources:
            log(f"sending ReadResourceRequest uri={r.uri}")
            result = await self.session.read_resource(r.uri)
            items = getattr(result, "contents", result)
            log(f"ReadResourceResult -> {[getattr(c, 'text', c) for c in items]}")

    async def list_and_get_prompts(self):
        log("sending ListPromptsRequest")
        prompts = await self.session.list_prompts()
        log(f"ListPromptsResponse -> {[p.name for p in prompts.prompts]}")
        for p in prompts.prompts:
            log(f"sending GetPromptRequest name={p.name}")
            got = await self.session.get_prompt(p.name, {"city": "Paris"})
            log(f"GetPromptResult -> {[m.content.text if hasattr(m.content, 'text') else m.content for m in got.messages]}")


class _StdioCtx:
    """Small adapter: stdio_client(...) as an object with __aenter__/__aexit__."""

    def __init__(self, params):
        self._cm = stdio_client(params)

    async def __aenter__(self):
        return await self._cm.__aenter__()

    async def __aexit__(self, *exc):
        return await self._cm.__aexit__(*exc)


async def main():
    python = str(ROOT / ".venv" / "bin" / "python")
    server = str(ROOT / "MCP" / "mcp_server.py")
    async with MCPClient([python, server]) as client:
        await client.list_tools()
        await client.call_tool("get_weather", {"city": "Paris"})
        await client.call_tool("add", {"a": 19, "b": 23})
        await client.list_and_read_resources()
        await client.list_and_get_prompts()


if __name__ == "__main__":
    asyncio.run(main())

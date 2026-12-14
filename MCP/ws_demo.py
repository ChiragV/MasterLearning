"""WebSocket transport demo (hand-rolled JSON-RPC over a persistent socket).

Teaching build, labelled as such: the current MCP spec's transports are stdio and
Streamable HTTP; this demo shows the WebSocket SHAPE (one persistent two-way socket,
frames both directions, no reconnect-per-message) so the trade-off vs HTTP+SSE is concrete.
Run: .venv/bin/python MCP/ws_demo.py   (starts server on 8767, runs client, stops)
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import websockets

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcp_server import get_weather_impl, add_impl  # noqa: E402

TOOLS = {"get_weather": get_weather_impl, "add": add_impl}
PORT = 8767


async def handler(ws):
    print(f"[ws][server] client connected remote={ws.remote_address}")
    async for raw in ws:
        req = json.loads(raw)
        print(f"[ws][server] frame <- {raw[:140]}")
        method, params = req.get("method"), req.get("params") or {}
        if method == "tools/list":
            result = {"tools": [{"name": n} for n in TOOLS]}
        elif method == "tools/call":
            fn = TOOLS[params["name"]]
            result = {"content": [{"type": "text", "text": str(fn(**params["arguments"]))}]}
        else:
            result = {"error": f"unknown method {method}"}
        out = json.dumps({"jsonrpc": "2.0", "id": req.get("id"), "result": result})
        await ws.send(out)
        print(f"[ws][server] frame -> {out[:140]}")
    print("[ws][server] client disconnected")


async def client():
    uri = f"ws://127.0.0.1:{PORT}"
    print(f"[ws][client] connecting {uri} (one socket, stays open)")
    async with websockets.connect(uri) as ws:
        for i, (method, params) in enumerate([
                ("tools/list", {}),
                ("tools/call", {"name": "get_weather", "arguments": {"city": "Tokyo"}}),
                ("tools/call", {"name": "add", "arguments": {"a": 40, "b": 2}})], start=1):
            payload = json.dumps({"jsonrpc": "2.0", "id": i, "method": method, "params": params})
            await ws.send(payload)
            print(f"[ws][client] frame -> {payload[:140]}")
            reply = await ws.recv()
            print(f"[ws][client] frame <- {reply[:200]}")


async def main():
    async with websockets.serve(handler, "127.0.0.1", PORT):
        print(f"[ws][server] listening ws://127.0.0.1:{PORT}")
        await client()
    print("[ws] demo done — compare: HTTP+SSE opens a stream per response; WS keeps one socket.")


if __name__ == "__main__":
    asyncio.run(main())

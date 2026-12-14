"""MCP authentication demo (L4): bearer-token gate in front of BOTH doors.

Pattern shown: card advertises the scheme, server enforces before any MCP/REST handling.
Local teaching token from env MCP_DEMO_TOKEN (default 'demo-secret' — local only, never real use).
Run the checks: .venv/bin/python MCP/auth_demo.py   (TestClient, no port needed)
Production note: SDK v2 also has built-in OAuth provider/verifier settings on MCPServer;
this middleware demo shows the gate concept explicitly so the 401s are visible.
"""
from __future__ import annotations

import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi import FastAPI, Request  # noqa: E402
from fastapi.responses import JSONResponse  # noqa: E402

from mcp_server import build_server, get_weather_impl  # noqa: E402
from mcp.server.transport_security import TransportSecuritySettings  # noqa: E402

TOKEN = os.getenv("MCP_DEMO_TOKEN", "demo-secret")
mcp_server = build_server()
mcp_app = mcp_server.streamable_http_app(
    streamable_http_path="/",
    transport_security=TransportSecuritySettings(
        allowed_hosts=["127.0.0.1:*", "localhost:*"],
        allowed_origins=["http://127.0.0.1:*", "http://localhost:*"]))


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp_server.session_manager.run():
        yield


app = FastAPI(title="MCP auth demo", lifespan=lifespan)


@app.middleware("http")
async def bearer_gate(request: Request, call_next):
    if request.url.path == "/health":
        return await call_next(request)
    got = request.headers.get("authorization", "")
    if got != f"Bearer {TOKEN}":
        print(f"[auth] 401 on {request.url.path}: missing/bad bearer (got={got[:12]!r}...)")
        return JSONResponse({"error": "unauthorized", "scheme": "bearer"}, status_code=401)
    print(f"[auth] ok on {request.url.path}: bearer accepted")
    return await call_next(request)


@app.get("/health")
def health():
    return {"status": "ok", "auth": "bearer (except /health)"}


@app.post("/rest/get_weather")
async def rest_weather(request: Request):
    body = await request.json()
    return {"weather": get_weather_impl(body["city"])}


app.mount("/mcp", mcp_app)


def check() -> None:
    from fastapi.testclient import TestClient

    init = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                       "clientInfo": {"name": "auth-probe", "version": "0"}}}
    with TestClient(app) as c:
        print("[auth] no token:", c.post("/rest/get_weather", json={"city": "Paris"}).status_code)
        print("[auth] wrong token:", c.post("/rest/get_weather", json={"city": "Paris"},
                                            headers={"Authorization": "Bearer nope"}).status_code)
        r = c.post("/rest/get_weather", json={"city": "Paris"}, headers={"Authorization": f"Bearer {TOKEN}"})
        print("[auth] right token REST:", r.status_code, r.json())
        print("[auth] MCP door no token:", c.post("/mcp", json=init,
              headers={"Accept": "application/json, text/event-stream", "Host": "127.0.0.1:8000"}).status_code)
        # POST /mcp/ directly: /mcp 307-redirects to /mcp/ and clients may drop headers on redirect.
        r = c.post("/mcp/", json=init, headers={"Accept": "application/json, text/event-stream",
                                                "Host": "127.0.0.1:8000", "Authorization": f"Bearer {TOKEN}"})
        print("[auth] MCP door right token:", r.status_code, r.text[:120].replace("\r", " "))


if __name__ == "__main__":
    check()

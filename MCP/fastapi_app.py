"""FastAPI door + MCP door: the same tools, two ways in.

Run: .venv/bin/python -m uvicorn MCP.fastapi_app:app --port 8000   (from repo root)
  REST door : POST /rest/get_weather {"city": "Paris"}     (plain FastAPI, no MCP — L3 comparison)
  MCP door  : JSON-RPC at /mcp  (streamable HTTP transport mounted by FastAPI)
  Docs      : http://127.0.0.1:8000/docs

This is the L3 'multiple ways' build: without MCP over FastAPI (manual REST + manual
tool calling in your client code) vs with MCP over FastAPI (standard protocol, any MCP client).
"""
from __future__ import annotations

import sys
from contextlib import asynccontextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi import FastAPI  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from mcp_server import build_server, get_weather_impl, add_impl  # noqa: E402

mcp_server = build_server()
from mcp.server.transport_security import TransportSecuritySettings  # noqa: E402

# SDK v2 enables DNS-rebinding protection by default; allow local hosts explicitly.
mcp_app = mcp_server.streamable_http_app(
    streamable_http_path="/",  # mounted at /mcp below, so inner path is /
    transport_security=TransportSecuritySettings(
        allowed_hosts=["127.0.0.1:*", "localhost:*"],
        allowed_origins=["http://127.0.0.1:*", "http://localhost:*"],
    ),
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp_server.session_manager.run():
        print("[fastapi] MCP session manager running, MCP door mounted at /mcp")
        yield


app = FastAPI(title="MasterLearning MCP+FastAPI", lifespan=lifespan)


class WeatherIn(BaseModel):
    city: str


class AddIn(BaseModel):
    a: float
    b: float


@app.get("/health")
def health():
    print("[fastapi] GET /health")
    return {"status": "ok", "doors": ["REST at /rest/*", "MCP at /mcp"]}


@app.post("/rest/get_weather")
def rest_get_weather(payload: WeatherIn):
    print(f"[fastapi] POST /rest/get_weather came through the REST door city={payload.city!r}")
    return {"city": payload.city, "weather": get_weather_impl(payload.city)}


@app.post("/rest/add")
def rest_add(payload: AddIn):
    print(f"[fastapi] POST /rest/add came through the REST door a={payload.a} b={payload.b}")
    return {"result": add_impl(payload.a, payload.b)}


app.mount("/mcp", mcp_app)
print("[fastapi] mounted MCP streamable-HTTP app at /mcp")

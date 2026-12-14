"""A2A server — hand-built protocol core (teaching build, no A2A SDK).

Implements the parts that matter for understanding, exactly as in plan.md:
  GET  /.well-known/agent-card.json   discovery (Agent Card)
  POST /                              JSON-RPC 2.0: message/send, tasks/get, tasks/cancel,
                                      tasks/pushNotificationConfig/set
  POST /stream                        message/stream -> SSE status updates + final artifact
Task states: submitted -> working -> completed | input-required | failed | canceled.
Every entry point prints [server] ... Auth: if A2A_API_KEY is set in .env, requests need
`Authorization: Bearer <key>` else 401 (advertised in the card). Run:
  .venv/bin/python A2A/a2a_server.py          # port 8765
"""
from __future__ import annotations

import json
import os
import threading
import time
import uuid
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

API_KEY = os.getenv("A2A_API_KEY", "")
PORT = int(os.getenv("A2A_PORT", "8765"))
BASE = f"http://127.0.0.1:{PORT}"

WEATHER = {"paris": "18C, light rain", "tokyo": "24C, clear", "london": "15C, cloudy"}
tasks: dict[str, dict] = {}
push_configs: dict[str, str] = {}


def log(*a):
    print("[server]", *a, flush=True)


def agent_card() -> dict:
    card = {
        "name": "weather-agent", "description": "Answers weather questions as A2A tasks.",
        "url": BASE, "version": "1.0",
        "protocolVersion": "0.3",
        "capabilities": {"streaming": True, "pushNotifications": True},
        "authentication": {"schemes": ["bearer"]} if API_KEY else {"schemes": []},
        "skills": [{"id": "weather", "name": "Weather lookup",
                    "description": "Get weather for a city. Ask in natural language.",
                    "examples": ["weather in Paris?"]}],
        "defaultInputModes": ["text"], "defaultOutputModes": ["text"],
    }
    log(f"agent card served (skills={[s['id'] for s in card['skills']]}, auth={'on' if API_KEY else 'off'})")
    return card


def run_task(task: dict) -> None:
    """Executor: text in -> artifact out, or input-required when a slot is missing."""
    text = task["message"]["parts"][0].get("text", "")
    log(f"task {task['id'][:8]} working on: {text!r}")
    task["state"] = "working"
    time.sleep(0.2)  # visible working state for polling/streaming demos
    low = text.lower()
    if "weather" in low:
        city = next((c for c in WEATHER if c in low), None)
        if city is None:
            task["state"] = "input-required"
            task["status_message"] = {"role": "agent", "parts": [
                {"type": "text", "text": "Which city? I know: " + ", ".join(sorted(WEATHER))}]}
            log(f"task {task['id'][:8]} -> input-required (no city slot)")
        else:
            task["state"] = "completed"
            task["artifacts"] = [{"parts": [{"type": "text", "text": f"{city}: {WEATHER[city]}"}]}]
            log(f"task {task['id'][:8]} -> completed artifact={WEATHER[city]}")
    else:
        task["state"] = "failed"
        task["status_message"] = {"role": "agent", "parts": [{"type": "text", "text": f"unsupported request: {text}"}]}
        log(f"task {task['id'][:8]} -> failed (unsupported)")
    webhook = push_configs.get(task["id"])
    if webhook:
        try:
            httpx.post(webhook, json={"taskId": task["id"], "state": task["state"]}, timeout=5)
            log(f"push notification sent to {webhook}")
        except Exception as e:
            log(f"push notification failed: {e}")


def public_task(task: dict) -> dict:
    out = {"id": task["id"], "contextId": task["contextId"], "state": task["state"],
           "history": [task["message"]]}
    for k in ("artifacts", "status_message"):
        if k in task:
            out["artifacts" if k == "artifacts" else "status"] = task[k]
    return out


app = FastAPI(title="A2A weather-agent (teaching build)")


@app.middleware("http")
async def auth_gate(request: Request, call_next):
    if API_KEY and request.url.path != "/.well-known/agent-card.json":
        if request.headers.get("authorization") != f"Bearer {API_KEY}":
            log(f"401: missing/bad bearer on {request.url.path}")
            return JSONResponse({"error": "unauthorized"}, status_code=401)
    return await call_next(request)


@app.get("/.well-known/agent-card.json")
def card():
    log(f"discovery: GET /.well-known/agent-card.json from {''}")
    return agent_card()


def rpc(method: str, params: dict) -> dict:
    log(f"JSON-RPC {method} params={json.dumps(params)[:160]}")
    if method == "message/send":
        msg = params["message"]
        task = {"id": str(uuid.uuid4()), "contextId": msg.get("contextId") or str(uuid.uuid4()),
                "state": "submitted", "message": msg}
        tasks[task["id"]] = task
        log(f"task created id={task['id'][:8]} state=submitted")
        threading.Thread(target=run_task, args=(task,), daemon=True).start()
        return public_task(task)
    if method == "tasks/get":
        task = tasks.get(params["id"])
        if not task:
            raise KeyError(f"unknown task {params['id']}")
        log(f"tasks/get id={task['id'][:8]} -> state={task['state']}")
        return public_task(task)
    if method == "tasks/cancel":
        task = tasks.get(params["id"])
        if task and task["state"] in ("submitted", "working"):
            task["state"] = "canceled"
            log(f"tasks/cancel id={task['id'][:8]} -> canceled")
        return public_task(task) if task else {"error": "unknown task"}
    if method == "tasks/pushNotificationConfig/set":
        push_configs[params["id"]] = params["pushNotificationConfig"]["url"]
        log(f"push config set task={params['id'][:8]} url={push_configs[params['id']]}")
        return {"id": params["id"], "pushNotificationConfig": params["pushNotificationConfig"]}
    raise ValueError(f"unknown method {method}")


@app.post("/")
async def handle_rpc(request: Request):
    body = await request.json()
    try:
        result = rpc(body["method"], body.get("params") or {})
        return {"jsonrpc": "2.0", "id": body.get("id"), "result": result}
    except Exception as e:
        log(f"RPC error: {e}")
        return {"jsonrpc": "2.0", "id": body.get("id"), "error": {"code": -32000, "message": str(e)}}


@app.post("/stream")
async def stream_rpc(request: Request):
    body = await request.json()
    log(f"message/stream params={json.dumps(body.get('params') or {})[:120]}")
    task = rpc("message/send", body["params"])

    def events():
        seen = set()
        while True:
            current = tasks[task["id"]]
            if current["state"] != task.get("_last"):
                payload = {"taskId": current["id"], "state": current["state"]}
                if "artifacts" in current:
                    payload["artifacts"] = current["artifacts"]
                yield f"event: update\ndata: {json.dumps(payload)}\n\n"
                log(f"sse -> state={current['state']}")
                if current["state"] in ("completed", "failed", "canceled", "input-required"):
                    break
            time.sleep(0.1)

    return StreamingResponse(events(), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn
    print(f"[server] A2A teaching server on {BASE} auth={'on' if API_KEY else 'off'}")
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")

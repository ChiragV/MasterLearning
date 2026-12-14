"""A2A client class. By default spawns the server subprocess, then demonstrates:
discovery (Agent Card) -> message/send -> poll tasks/get -> streaming -> cancel -> auth-off note.

Run: .venv/bin/python A2A/a2a_client.py
If A2A_API_KEY is set in .env the client sends it as a bearer token.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
ROOT = Path(__file__).resolve().parent.parent
BASE = os.getenv("A2A_BASE", "http://127.0.0.1:8765")
KEY = os.getenv("A2A_API_KEY", "")


def log(*a):
    print("[client]", *a, flush=True)


class A2AClient:
    def __init__(self, base: str = BASE):
        self.base = base
        self.headers = {"Authorization": f"Bearer {KEY}"} if KEY else {}
        self.card: dict = {}

    def discover(self) -> dict:
        log(f"GET {self.base}/.well-known/agent-card.json")
        self.card = httpx.get(f"{self.base}/.well-known/agent-card.json", timeout=10).json()
        log(f"discovered agent={self.card['name']} url={self.card['url']} skills={[s['id'] for s in self.card['skills']]}")
        return self.card

    def _rpc(self, method: str, params: dict) -> dict:
        log(f"POST {method} {json.dumps(params)[:120]}")
        r = httpx.post(self.base + "/", json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
                       headers=self.headers, timeout=10)
        log(f"  -> HTTP {r.status_code}")
        r.raise_for_status()
        return r.json()["result"]

    def send(self, text: str, context_id: str | None = None) -> dict:
        return self._rpc("message/send", {"message": {
            "role": "user", "parts": [{"type": "text", "text": text}], "contextId": context_id}})

    def poll(self, task_id: str, timeout_s: float = 8) -> dict:
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            task = self._rpc("tasks/get", {"id": task_id})
            log(f"  poll -> state={task['state']}")
            if task["state"] in ("completed", "failed", "canceled", "input-required"):
                return task
            time.sleep(0.3)
        raise TimeoutError(f"task {task_id} not finished in {timeout_s}s")

    def stream(self, text: str):
        log("POST /stream (message/stream, SSE)")
        with httpx.stream("POST", self.base + "/stream",
                          json={"jsonrpc": "2.0", "id": 1, "method": "message/stream",
                                "params": {"message": {"role": "user", "parts": [{"type": "text", "text": text}]}}},
                          headers=self.headers, timeout=15) as r:
            for line in r.iter_lines():
                if line.startswith("data:"):
                    payload = json.loads(line[5:])
                    log(f"  sse state={payload['state']} artifacts={payload.get('artifacts')}")
                    if payload["state"] in ("completed", "failed", "canceled", "input-required"):
                        return payload


def main():
    proc = subprocess.Popen([str(ROOT / ".venv/bin/python"), str(ROOT / "A2A/a2a_server.py")],
                            stdout=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                httpx.get(BASE + "/.well-known/agent-card.json", timeout=2)
                break
            except Exception:
                time.sleep(0.2)
        client = A2AClient()
        client.discover()
        task = client.send("What is the weather in Paris?")
        done = client.poll(task["id"])
        print("[client] final artifacts:", done.get("artifacts"))
        ask = client.send("What is the weather?")
        answer = client.poll(ask["id"])
        print("[client] input-required status:", answer.get("status"))
        print("[client] streaming demo:")
        client.stream("weather in Tokyo?")
        doomed = client.send("weather in London?")
        print("[client] cancel demo:", client._rpc("tasks/cancel", {"id": doomed["id"]})["state"])
    finally:
        proc.terminate()
        log("server subprocess stopped")


if __name__ == "__main__":
    main()

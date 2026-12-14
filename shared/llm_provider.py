"""Central, model-agnostic LLM access for MasterLearning.

No folder talks to a model SDK directly. Every lesson imports from here.
Config lives in repo-root `.env`:
  MODEL_PROVIDER=muse-ember-1.1   (default assumed model)
  MODEL_BASE_URL=...              (OpenAI-compatible base URL, e.g. https://host/v1)
  MODEL_API_KEY=...
  LLM_STUB=off                    (central stub switch; default off = real output only)

Stub rule: when LLM_STUB=on, replies are canned, every one prints [stub], and the run
does NOT count as validation. When off, a missing endpoint/key fails loudly.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def stub_enabled() -> bool:
    return os.getenv("LLM_STUB", "off").strip().lower() == "on"


class ProviderNotConfigured(RuntimeError):
    pass


@dataclass
class ToolCall:
    name: str
    arguments: dict = field(default_factory=dict)


@dataclass
class ChatResult:
    content: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)


class BaseProvider:
    name = "base"

    def chat(self, messages: list[dict]) -> str:
        return self.chat_with_tools(messages, tools=None).content

    def chat_with_tools(self, messages, tools=None) -> ChatResult:  # pragma: no cover
        raise NotImplementedError

    def structured(self, messages, schema: dict) -> dict:
        prompt = messages + [{"role": "user", "content":
                              f"Respond with JSON matching this schema only: {json.dumps(schema)}"}]
        return json.loads(self.chat(prompt))

    def embed(self, texts: list[str]) -> list[list[float]]:  # pragma: no cover
        raise NotImplementedError

    def stream(self, messages):  # pragma: no cover
        yield self.chat(messages)


class MuseEmberAdapter(BaseProvider):
    """OpenAI-compatible HTTP adapter. Default model: muse-ember-1.1."""

    def __init__(self):
        self.name = os.getenv("MODEL_PROVIDER", "muse-ember-1.1")
        self.base_url = os.getenv("MODEL_BASE_URL", "").rstrip("/")
        self.api_key = os.getenv("MODEL_API_KEY", "")

    def _require_config(self):
        if not self.base_url or not self.api_key:
            raise ProviderNotConfigured(
                "[provider] MODEL_BASE_URL / MODEL_API_KEY not set in .env. "
                "Real output unavailable (see STUCK.md). "
                "Set LLM_STUB=on centrally only as a deliberate, recorded choice."
            )

    def _post(self, path: str, payload: dict) -> dict:
        self._require_config()
        r = httpx.post(f"{self.base_url}{path}", json=payload,
                       headers={"Authorization": f"Bearer {self.api_key}"}, timeout=60)
        print(f"[provider] POST {path} model={self.name} -> HTTP {r.status_code}")
        r.raise_for_status()
        return r.json()

    def chat_with_tools(self, messages, tools=None) -> ChatResult:
        payload = {"model": self.name, "messages": messages}
        if tools:
            payload["tools"] = tools
        data = self._post("/chat/completions", payload)
        msg = data["choices"][0]["message"]
        calls = []
        for tc in msg.get("tool_calls") or []:
            fn = tc.get("function", {})
            raw = fn.get("arguments") or "{}"
            calls.append(ToolCall(fn.get("name", ""), json.loads(raw) if isinstance(raw, str) else raw))
        return ChatResult(msg.get("content") or "", calls)

    def embed(self, texts):
        data = self._post("/embeddings", {"model": self.name, "input": texts})
        return [d["embedding"] for d in sorted(data["data"], key=lambda d: d["index"])]


class StubAdapter(BaseProvider):
    """Canned replies, only via the central LLM_STUB=on switch. Always labelled."""

    def __init__(self):
        self.name = "stub"

    def _mark(self, what):
        print(f"[stub] LLM_STUB=on — canned {what}. This run does NOT count as validation.")

    def chat_with_tools(self, messages, tools=None) -> ChatResult:
        self._mark("chat reply")
        return ChatResult("[stub] canned reply: hello from the stub provider.")

    def embed(self, texts):
        self._mark("embeddings")
        return [[0.0] * 8 for _ in texts]


_provider = None


def get_provider() -> BaseProvider:
    global _provider
    if _provider is None:
        _provider = StubAdapter() if stub_enabled() else MuseEmberAdapter()
        print(f"[provider] active={_provider.name} stub={stub_enabled()}")
    return _provider


if __name__ == "__main__":
    p = get_provider()
    try:
        print(p.chat([{"role": "user", "content": "Say hello in one short sentence."}]))
    except ProviderNotConfigured as e:
        print(e)

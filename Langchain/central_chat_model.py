"""LangChain chat-model wrapper around the central provider.

This is the model-agnostic point: LangChain code talks to this class,
this class talks to shared/llm_provider.py, which talks to muse-ember-1.1.
Swap provider/model in .env only — no LangChain code changes.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.llm_provider import get_provider  # noqa: E402

from langchain_core.callbacks import CallbackManagerForLLMRun  # noqa: E402
from langchain_core.language_models import BaseChatModel  # noqa: E402
from langchain_core.messages import AIMessage, BaseMessage  # noqa: E402
from langchain_core.outputs import ChatGeneration, ChatResult  # noqa: E402


class CentralProviderChatModel(BaseChatModel):
    @property
    def _llm_type(self) -> str:
        return "central-provider"

    def _generate(self, messages: list[BaseMessage], stop=None, run_manager=None, **kwargs) -> ChatResult:
        payload = [{"role": m.type if m.type in ("human", "ai", "system") else "user",
                    "content": str(m.content)} for m in messages]
        payload = [{"role": {"human": "user", "ai": "assistant"}.get(m["role"], m["role"]), "content": m["content"]}
                   for m in payload]
        print(f"[lc-model] sending {len(payload)} messages to central provider")
        text = get_provider().chat(payload)
        print(f"[lc-model] reply: {text[:120]!r}")
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=text))])

    async def _agenerate(self, messages, stop=None, run_manager=None, **kwargs):
        return self._generate(messages, stop=stop, run_manager=run_manager, **kwargs)

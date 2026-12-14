"""LangChain folder core: same task three ways, with callback traces.

Task: turn a city + weather fact into one friendly sentence.
  L0 plain Python (no LangChain)   -> plain_sentence()
  L1 LCEL chain                   -> build_chain()  (prompt | model | parser)
  L2 behind the scenes            -> PrintingCallback shows each runnable's input/output
Run: .venv/bin/python Langchain/chains.py   (model step needs the endpoint — see STUCK.md)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain_core.callbacks import BaseCallbackHandler  # noqa: E402
from langchain_core.output_parsers import StrOutputParser  # noqa: E402
from langchain_core.prompts import PromptTemplate  # noqa: E402

from central_chat_model import CentralProviderChatModel  # noqa: E402


class PrintingCallback(BaseCallbackHandler):
    """L2: LangChain calls these hooks itself — this is how you see inside a chain."""

    def on_chain_start(self, serialized, inputs, **kw):
        print(f"[lc] chain START {serialized.get('name') if isinstance(serialized, dict) else ''} inputs={str(inputs)[:160]}")

    def on_chain_end(self, outputs, **kw):
        print(f"[lc] chain END outputs={str(outputs)[:160]}")

    def on_llm_start(self, serialized, prompts, **kw):
        print(f"[lc] llm START prompts={[str(p)[:160] for p in prompts]}")


def plain_sentence(city: str, fact: str) -> str:
    """L0: no framework. f-string in, sentence out."""
    print(f"[plain] city={city} fact={fact}")
    return f"{city}: {fact}."


def build_chain():
    """L1: LCEL composition. The `|` operator pipes prompt -> model -> parser."""
    prompt = PromptTemplate.from_template(
        "Write one friendly sentence about the weather. City: {city}. Fact: {fact}.")
    return prompt | CentralProviderChatModel() | StrOutputParser()


if __name__ == "__main__":
    print("== L0 plain ==")
    print(plain_sentence("Paris", "18C, light rain"))
    print("\n== L1 LCEL chain with callbacks (needs endpoint) ==")
    try:
        out = build_chain().invoke({"city": "Paris", "fact": "18C, light rain"},
                                   config={"callbacks": [PrintingCallback()]})
        print("[lc] final:", out)
    except Exception as e:
        print(f"[lc] model step unavailable: {e}")

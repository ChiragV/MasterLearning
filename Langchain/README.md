# Langchain

**Plain words:** LangChain wires prompt → model → parser into composable chains
(`prompt | model | parser`) with callbacks at every step.

**Behind the scenes:** each runnable calls callbacks (`on_chain_start/end`, `on_llm_start`)
with its exact input/output. `chains.py:PrintingCallback` shows the inside of a chain live.

**When NOT to use it:** when the plain-Python version (L0 in `chains.py`) is just as clear —
LangChain earns its keep with many interchangeable components, callbacks, and streaming.
If the L0/L1 diff shows no gain for your task, ship L0. That judgement is the lesson.

## Files

| File | What |
|---|---|
| `chains.py` | L0 plain vs L1 LCEL chain, same task; callback trace |
| `central_chat_model.py` | `BaseChatModel` wrapping `shared/llm_provider.py` — model-agnostic point |
| `01_langchain.ipynb` | Notebook: L0 → L1 → L2 callbacks → L3 ways compared |

## Ladder

L0 plain → L1 chain → L2 callbacks/behind scenes → L3 chain vs agent vs plain code,
LCEL vs older chains → L4 streaming/async + when it hides too much → L5 break: remove the
parser / break the template, watch the callback trace pinpoint the failing step.

Run: `.venv/bin/python Langchain/chains.py` (model step needs endpoint — STUCK.md).

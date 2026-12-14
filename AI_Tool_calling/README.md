# AI_Tool_calling

**Plain words:** the model never runs your code. It returns a structured *tool call*
(name + arguments); your code runs the function and sends the result back.

**Behind the scenes:** user text → model reply carrying `tool_calls` → your `dispatch()`
runs each call → results appended to the conversation → model answers in plain words.
`tools.py` prints all four payloads with `[model]` / `[dispatch]` / `[tool]` labels.

**When NOT to use tool calling:** for pure text transformation use structured output
instead; for multi-step autonomy use `Agent_Loop/`; for standardised external tools use `MCP/`.

## Ladder

| Level | Where | Done when |
|---|---|---|
| L0 by hand | `run_by_hand` in `tools.py`, notebook cell 1 | Text parsed and dispatched, trace printed |
| L1 provider tool calling | `run_with_model`, notebook | Real model call round-trip (needs endpoint — STUCK.md) |
| L2 behind-scenes trace | notebook | All 4 payloads visible in output |
| L3 multiple ways | notebook | Manual parse vs provider vs structured output compared |
| L4 advanced | notebook | Bad args fed back as error; parallel calls shown |
| L5 break/fix | notebook | Wrong tool name → error → model-visible recovery message |

Run: `python tools.py` from this folder (use repo `.venv`), or open `01_tool_calling.ipynb`.
Model access is central: `shared/llm_provider.py` only — never a provider SDK here.

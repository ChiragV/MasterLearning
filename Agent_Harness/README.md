# Agent_Harness — the scaffold around the loop

**Plain words:** the harness is everything around the agent loop — permissions, budgets,
sandbox, logging, checkpoints. The model proposes; the harness decides what may happen.

**Behind the scenes, per step:** decider proposes → `[harness]` permission check
(allow / ask / deny) → budget check → tool runs → step logged to `steps.jsonl` →
checkpoint saved. `agent_harness.py` prints every one of those decisions.

**When NOT to build a harness:** a one-off script with one trusted tool. The moment an
agent can spend money, touch files, or loop forever, the harness is the product.

## Files

| File | What |
|---|---|
| `agent_harness.py` | `AgentHarness` class wrapping `../Agent_Loop`: permissions, approve hook, token budget, JSONL step log, checkpoint save/load |
| `01_harness.ipynb` | Notebook: raw loop risks → harness run → deny/ask/budget demos → L5 runaway stopped |

Naming: *agent harness* (this folder) **runs** agents. *Eval harness* (`../EVAL/`) **tests** them.

## Ladder

L0 raw loop unbounded → L1 minimal harness (limits + log) → L2 per-step pipeline trace →
L3 hand harness vs LangGraph runtime vs coding-agent harness shape → L4 sandbox/permissions/
budgets/checkpoints/observability/hooks → L5 runaway agent stopped by budget + permission fix.

Run: `.venv/bin/python Agent_Harness/agent_harness.py` (L0 path needs no model endpoint).

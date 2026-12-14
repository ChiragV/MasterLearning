# Agent_Loop

**Plain words:** ask the model, run what it picks, show it the result, repeat until done.

**Behind the scenes:** each turn builds messages from history → decider returns an action →
your code dispatches it → the observation is appended. `agent_loop.py` prints
`[agent] turn / thought / action / observation` every turn. No hidden framework steps.

**When NOT to use a raw loop:** when you need checkpoints, human approval, or persistence —
that is `LangGraph/`; when you need permissions/budgets/sandbox — that is `Agent_Harness/`.

## Ladder

| Level | Where | Done when |
|---|---|---|
| L0 raw loop | `python_decider_plan` (plain Python decider) | Trace shows call → observation → finish |
| L1 provider decider | `provider_decider` via `shared/llm_provider.py` | Real model drives ≥2 turns (needs endpoint — STUCK.md) |
| L2 behind scenes | notebook trace | You can point at who decides what, each turn |
| L3 multiple ways | notebook | Raw loop vs ReAct prompt vs LangGraph compared |
| L4 guardrails | `AgentLoop` | `max_steps` + repeat-spin stop demonstrated |
| L5 break/fix | notebook spin demo | Spinning decider stopped and explained |

Run: `.venv/bin/python agent_loop.py` or open `01_agent_loop.ipynb`.

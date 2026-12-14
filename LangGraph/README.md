# LangGraph

**Plain words:** an agent loop drawn as a graph — nodes do steps, edges move between them,
shared state flows through. Cycles replace the `while` loop.

**Behind the scenes:** each node receives the full state and returns a *partial update*;
LangGraph merges it and prints via `stream()`. `graph_agent.py` prints `[graph]` node entry
and state after every node, so the super-step flow is visible.

**When NOT to use it:** a straight-line chain (`Langchain/`) or the raw loop
(`Agent_Loop/`) is enough. LangGraph earns its keep with cycles, checkpoints,
human interrupts, and resumable runs.

## Files

| File | What |
|---|---|
| `graph_agent.py` | StateGraph: plan → act → check → (loop back to plan, or finish). Scripted decider L0; provider node via central provider for L1 |
| `01_langgraph.ipynb` | Notebook: L0 hand loop → L1 graph → L2 stream/state traces → L3 ways compared → L4 interrupt/checkpoint (needs endpoint for model node) |

## Ladder

L0 while-loop as explicit state → L1 graph invoke/stream → L2 node/state-diff traces →
L3 raw loop vs LangGraph vs LangChain agent on the same task → L4 cycles with budgets,
checkpoint+resume, human approval interrupt → L5 infinite cycle (route loop) caught by step budget.

Run: `.venv/bin/python LangGraph/graph_agent.py`

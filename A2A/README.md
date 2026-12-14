# A2A — agent-to-agent protocol

**Plain words:** MCP connects an agent to tools. A2A connects an agent to another agent,
as a standard "task" with discovery, states, streaming, and artifacts.

**Behind the scenes:** client fetches the Agent Card at `/.well-known/agent-card.json` →
sends `message/send` → server creates a Task (`submitted → working`) → client polls
`tasks/get` or consumes the SSE stream → terminal state (`completed` with artifacts,
`input-required` when the agent must ask back, `failed`, `canceled`).

**When NOT to use A2A:** same-process delegation (direct call), your own fixed API
(plain REST), or wrapping one tool (MCP). A2A pays off when agents are separate,
discovered at runtime, and long-running.

## This build (hand-built protocol core — every message visible)

| File | What |
|---|---|
| `a2a_server.py` | FastAPI server: Agent Card, JSON-RPC (`message/send`, `tasks/get`, `tasks/cancel`, push config), SSE `/stream`, optional bearer auth via `A2A_API_KEY`, push webhook on completion |
| `a2a_client.py` | `A2AClient` class: discover → send → poll / stream / cancel. `python a2a_client.py` runs the whole demo |
| `01_a2a_live.ipynb` | Notebook: L0 by-hand comparison → live server trace → input-required round trip |

Teaching choice: no A2A SDK yet, deliberately — the hand-built core shows exactly what an
SDK would hide (card shape, task states, SSE framing). Comparing with the official SDK is an L3 exercise.

## Ladder

| Level | Done when |
|---|---|
| L0 by hand | Direct-call / REST / MCP-to-agent comparison in notebook |
| L1 discovery | Agent Card fetched and printed before any task |
| L2 lifecycle trace | submitted→working→completed seen in both poll and stream modes |
| L3 multiple ways | Poll vs stream vs push config; MCP-as-agent hack discussed |
| L4 advanced | Auth on/off (401 printed), input-required = agent asks back, cancel mid-task |
| L5 break/fix | Unknown task id error; server down at discovery; cancel race observed |

Run: `.venv/bin/python A2A/a2a_client.py` from repo root.

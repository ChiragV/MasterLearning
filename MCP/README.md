# MCP — detailed plan (this detail lives here, not in root plan.md)

## MCP detailed outline

MCP is a protocol: a standard way for a client (your app/agent) to ask a
server for tools, data, and prompts. Learn it four ways:

### L0 — Without MCP: plain tool calling by hand

- You write the tool list yourself as JSON schema.
- You call the model, parse its tool-call reply, run the Python function, send the result back.
- Print every step. Feel the pain: parsing, errors, no standard, every client is custom.
- Files: `without_mcp/tool_calling_by_hand.py` — one tool (`get_weather`), no framework.

### L1 — With MCP, no framework magic first (raw protocol)

- See the raw JSON-RPC messages over stdio: `initialize`, `tools/list`,
  `tools/call`, `notifications/initialized`.
- Print the exact bytes both sides send/receive.
- `ListToolsRequest` / `ListToolsResponse` explained:
  - **[client]** sends `ListToolsRequest` right after `initialize` handshake.
  - **[server]** handler receives it, returns `ListToolsResponse` (name, description, input schema per tool).
  - **[client]** caches that list, shows it to the model. Called again only on refresh/reconnect.
- Same for the other methods: when called, who calls, what comes back — a table in README.

### L2 — With the Python SDK, as classes (the main build)

Two `.py` classes, both fully logged (`[client] …` / `[server] …` on every call):

- `MCP/mcp_server.py` — server class registering tools, resources, prompts.
- `MCP/mcp_client.py` — client class: connect → initialize → list → call → close.
- `MCP/notebook.ipynb` imports both classes and drives L0→L4 cells stepwise.

### L3 — Same server, multiple ways (compare and conclude)

| Way | How | When to pick it |
|---|---|---|
| Raw JSON-RPC by hand | You write framing/parsing | Learning only |
| Python SDK over stdio | `mcp` package, local subprocess | Local tools, Claude Desktop style |
| Python SDK + FastAPI | Same tools exposed as HTTP endpoints | You want a normal web API + docs |
| **FastAPI + MCP (combined)** | FastAPI app mounts MCP streamable-HTTP transport | Production-style remote MCP server |
| Without FastAPI, direct | SDK transport only, no web framework | Minimal remote server |

For FastAPI way: show the ordinary REST endpoint AND the MCP endpoint side by
side — same tool, two doors. Print which door a call came through.
Also: **without MCP over FastAPI** (plain REST + manual tool calling) vs
**with MCP over FastAPI**, so the protocol's added value is visible.

### Transports — all of them, same tool, swap the transport only

1. **stdio** — client spawns server as subprocess. Default, simplest.
2. **Streamable HTTP** — server on a port, POST + SSE stream back. Current standard.
3. **WebSocket** — persistent two-way socket. When to prefer it over HTTP+SSE.
4. (Legacy) plain HTTP+SSE two-endpoint — know it exists, know it was replaced.
Print `[transport]` line at connect/send/receive in each case.

### L4 — Advanced MCP (the parts people skip)

- **Tools vs Resources vs Prompts** — decision table:
  tool = model calls it (action), resource = app reads it (data, URI like `file://`),
  prompt = user picks it (template). One example of each, same server.
- **Sampling** — server asks the *client's* model to run text generation
  (client-side callback). Print the round-trip: server → client → model → back.
- **Elicitation** — server asks the *user* for input mid-task (form/input request).
  Print the prompt shown, the answer returned, and the decline/cancel path.
- **Authentication** — OAuth/bearer token on HTTP transport: reject without token,
  accept with token. Print `401` vs success both sides. Who validates: server.
- **Roots, notifications, ping, progress, cancellation** — one tiny demo each:
  what triggers it, what the log line looks like.
- **Errors** — tool raises → `isError` result vs protocol error. Bad schema → validation error.
- **Sessions/state** — what survives between calls over HTTP, what does not.

### L5 — Break it, then fix it

- Kill the server mid-call. Send a tool the server never listed. Send malformed JSON.
- Slow tool + timeout. Watch client recovery (or failure) in the logs.
- Done when: notebook trace shows a full clean run and each failure above, labelled.

### MCP folder deliverables checklist

- [ ] `without_mcp/` by-hand tool calling, fully printed
- [ ] Raw JSON-RPC trace + method table (`ListToolsRequest/Response` etc.)
- [ ] `mcp_server.py` + `mcp_client.py` classes, logged both sides
- [ ] FastAPI door + MCP door, and FastAPI-without-MCP comparison
- [ ] stdio, Streamable HTTP, WebSocket — same tool, three transports
- [ ] Tools/Resources/Prompts decision table + one of each
- [ ] Sampling, Elicitation, Authentication demos
- [ ] Break-it section with labelled failures

---

## Implementation status (built)

- [x] `mcp_server.py` (MCPServer class, SDK v2) + `mcp_client.py` (client class), logged both sides — stdio demo verified end-to-end (initialize, list/call tools, resource, prompt), exit 0.
- [x] FastAPI door (`fastapi_app.py`): REST at `/rest/*` + MCP streamable-HTTP mounted at `/mcp` — both verified. SDK v2 lessons recorded in code: stderr-only server logging, `streamable_http_path="/"`, explicit `allowed_hosts` for DNS-rebinding protection.
- [x] `01_mcp_live.ipynb` drives L0 → stdio → FastAPI doors.
- [x] WebSocket transport demo (`ws_demo.py`) — hand-rolled JSON-RPC over one persistent socket, frames printed both sides (labelled teaching build; spec transports are stdio + Streamable HTTP).
- [x] Sampling + elicitation (`advanced_server.py` / `advanced_client.py`) — server requests client model text and user input mid-tool-call; wiring verified with central `LLM_STUB=on` (labelled `[stub]`, not validation) and scripted demo user for elicitation. Real sampling needs the endpoint (STUCK.md). Note: SDK warns sampling is deprecated in newer spec — elicitation is the durable pattern.
- [x] Authentication demo (`auth_demo.py`) — bearer gate on both doors: 401 without/with wrong token, 200 with token, REST and MCP initialize.
- [x] Break-it lab (`break_lab.py`) — malformed bytes, unknown tool (`Unknown tool: ...` result), client-abandoned call; recovery levers named in output.

---

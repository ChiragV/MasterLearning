# STUCK — log and move on

Rule (see plan.md): when blocked, append an entry here — date, folder, what is blocked,
what was tried, resume condition — then move to the next folder. Never fake a pass.
A folder with an open entry here is "in progress", not done.

## Open entries

### 2026-12-14 — embeddings endpoint not offered by Meta Model API
- Blocked: `POST /embeddings` on `https://api.meta.ai/v1` returns 404. Meta's API reference
  lists Responses, Chat Completions, Messages, and Models — no embeddings endpoint.
  Affects: `RAG/` embedding retrieval (L1), `RAGAs/` embedding-based metrics.
  Keyword retrieval (RAG L0) and all chat/tool features work.
- Tried: verified live — chat and tool calls return HTTP 200 with `muse-ember-1.1`.
- Resume: add a local embedding adapter (e.g. sentence-transformers) inside
  `shared/llm_provider.py` as a second adapter, or wire embeddings when/if the API offers them.

## Cleared

### 2026-12-14 — model endpoint (cleared same day)
- Was: no verified endpoint; then HTTP 401s from `graph.facebook.com/v27.0` (wrong host —
  that is the Graph API, not the Model API).
- Fix: `MODEL_BASE_URL=https://api.meta.ai/v1` (per Meta docs), bearer key auth already correct.
- Evidence: chat HTTP 200 ("hello from test"), tool call returned `get_weather {city: Paris}`,
  and `AI_Tool_calling/tools.py` ran a full real round trip (Tokyo weather answer).


# STUCK — log and move on

Rule (see plan.md): when blocked, append an entry here — date, folder, what is blocked,
what was tried, resume condition — then move to the next folder. Never fake a pass.
A folder with an open entry here is "in progress", not done.

## Open entries

### 2026-12-14 — scaffold / model endpoint
- Blocked: `muse-ember-1.1` endpoint not yet verified callable from the local venv
  (no `MODEL_BASE_URL`/`MODEL_API_KEY` in `.env` yet).
- Tried: central provider built with stub off by default; real call fails loudly when unconfigured.
- Resume: provide base URL + key in `.env`, run the provider check in `shared/llm_provider.py`,
  then set/confirm `MODEL_PROVIDER=muse-ember-1.1`.

## Cleared

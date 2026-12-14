# MasterLearning

Learn each AI-engineering concept the same way: raw by hand → basic → behind the scenes
with prints on both sides → the same task multiple ways → advanced parts → break it and fix it.
Full design: [plan.md](plan.md). Blockers live in [STUCK.md](STUCK.md) — logged, never faked.

Setup (local venv, Homebrew Python):

```bash
brew install python@3.12
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill MODEL_BASE_URL / MODEL_API_KEY; LLM_STUB stays off by default
```

All model access goes through `shared/llm_provider.py` (model-agnostic, default
`muse-ember-1.1`). Lessons run with real output; a stub exists only behind the central
`LLM_STUB` switch and never counts as validation.

## Progress

| Folder | Tier | Status |
|---|---|---|
| AI_Tool_calling | Deep | Built — L0 runs; model cells await endpoint (STUCK.md) |
| Agent_Loop | Standard | Built — L0 loop + guards run; provider decider awaits endpoint |
| MCP | Deep | Built (deep) — stdio, FastAPI doors, WS, sampling/elicitation wiring, auth, break lab; real sampling needs endpoint |
| A2A | Deep | Built (deep) — discovery, poll/stream/cancel/input-required verified live |
| Langchain | Standard | Built — plain vs LCEL + callbacks run; model step awaits endpoint |
| RAG | Deep | Built (deep) — keyword retrieval runs; embeddings/answering await endpoint |
| LangGraph | Deep | Built (deep) — graph invoke/stream + cycle guard run |
| LLM_Ask_Question | Standard | Built — ClarifyLoop ask/assume matrix runs (demo user labelled) |
| Agent_Harness | Standard | Built — permissions/budget/log/checkpoint demos run |
| Playwright | Standard | Built — real Chromium demo + locator break/fix run |
| ComputerUse | Standard | Built — scripted L0 runs; provider loop awaits endpoint |
| ML | Standard | Built — honest pipeline, leakage + overfit demos run with numbers |
| GraphDB (LadybugDB) | Standard (rich) | Built (rich) — hand BFS, NetworkX, LadybugDB embedded all run |
| GPS_and_Maps | Light | Built (light) — haversine, glitch filter, GPX round-trip run |
| RAGAs | Standard | Built — L0 hand judge runs; L1 metrics await endpoint (judge+embeddings) |
| EVAL | Standard | Built — deterministic suite runs (2 pass, labelled fails); LLM judge awaits endpoint |
| Prompt_Injection | Standard | Built — payload/defence transforms run; live-model attack awaits endpoint |
| Git | Standard | Built — self-running lab: add/commit/branch/worktree/merge/conflict/push-shape/mess+recover |

Folder template: `README.md` (concept three ways + ladder map) + notebook `01_*.ipynb`
(each cell prints, `[label]` traces) + `.py` classes where lifecycle matters + `exercise/`.

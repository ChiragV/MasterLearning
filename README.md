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
| AI_Tool_calling | Deep | In progress — L0 by-hand runs; model cells await endpoint (STUCK.md) |
| Agent_Loop | Standard | In progress — loop class built; model turns await endpoint (STUCK.md) |
| MCP | Deep | In progress — stdio server/client built; detail in MCP/README.md |
| A2A | Deep | Pending |
| Langchain | Standard | Pending |
| RAG | Deep | Pending |
| LangGraph | Deep | Pending |
| LLM_Ask_Question | Standard | Pending |
| Agent_Harness | Standard | Pending |
| Playwright | Standard | Pending |
| ComputerUse | Standard | Pending |
| ML | Standard | Pending |
| GraphDB (LadybugDB) | Standard (rich) | Pending |
| GPS_and_Maps | Light | Pending |
| RAGAs | Standard | Pending |
| EVAL | Standard | Pending |
| Prompt_Injection | Standard | Pending |
| Git | Standard | Pending (lab repo exercise) |

Folder template: `README.md` (concept three ways + ladder map) + notebook `01_*.ipynb`
(each cell prints, `[label]` traces) + `.py` classes where lifecycle matters + `exercise/`.

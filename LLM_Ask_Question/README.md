# LLM_Ask_Question — ask back instead of assuming

**Plain words:** when a request is missing a piece that changes the work, ask one good
question instead of confidently building the wrong thing.

**Behind the scenes:** parse → fill known slots → mark missing → cost judgement
(*wrong-assumption cost vs asking cost*) → ask one question with options and a why →
fold the answer in → proceed, disclosing assumptions. `clarify.py` prints the slot
table and the decision every round (`[clarify] ...`).

**When NOT to ask:** cheap + reversible choices — assume, disclose, proceed
("assuming formal tone; say the word to change it"). Asking about everything is its own failure mode.

## Files

| File | What |
|---|---|
| `clarify.py` | `ClarifyLoop` class, ask-vs-assume matrix, rule-based slot extraction (L0), explore-before-asking helper |
| `01_clarify.ipynb` | Notebook: L0 rules → L1 provider-proposed questions (needs endpoint) → L3 ways to ask → L5 both failure extremes |

## Ladder

L0 slot checks by hand → L1 model lists unknowns + drafts the question via central provider →
L2 decision-flow trace → L3 rule slots vs model questions vs option-buttons vs form (MCP elicitation link) →
L4 judgement: explore-first (coding-platform pattern), question budget, resumable slot state →
L5 break both ways: never-ask builds wrong thing; always-ask interrogates forever.

Run: `.venv/bin/python LLM_Ask_Question/clarify.py`
Demo responders in notebook/`__main__` are labelled scripted demo users, not model output.

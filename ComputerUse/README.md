# ComputerUse

**Plain words:** the model looks at the screen, decides the next click/type, you act,
then you check the screen again. Repeat.

**Behind the scenes:** observation (screenshot and/or page text) → provider returns one
JSON action → allow-list check → Playwright acts → verify by re-reading the page.
`computer_use.py` prints `[cu] decide / act / verify` at every step.

**When NOT to use it:** a scripted Playwright flow (`../Playwright/`) or a normal API
does the job. Computer use is for flows you cannot script in advance — and it must
always run inside guards (step cap, allow-listed actions, verify step).

## Files

| File | What |
|---|---|
| `computer_use.py` | `ComputerUseLoop` (provider decider, needs endpoint) + `act_on_page` allow-list executor + L0 scripted demo |
| `01_computer_use.ipynb` | Notebook: L0 scripted → L1 loop anatomy → L3 grounding ways → L4 safety rails → L5 wrong-click caught by verify |

## Ladder

L0 scripted steps → L1 screenshot→decide→act loop → L2 loop anatomy (observation size,
action space, grounding) → L3 coordinate vs element-ref vs hybrid; screenshot-only vs page-text →
L4 rails: allow-list, step/cost caps, verify-after-act → L5 wrong action caught by verify, prompt/guard fixed.

Run: `.venv/bin/python ComputerUse/computer_use.py` (L0 runs now; L1 needs endpoint — STUCK.md).

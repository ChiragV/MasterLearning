"""ComputerUse core: screenshot -> provider decides -> act -> verify, looped.

L0 (runs anywhere): scripted steps from ../Playwright — same actions, no model.
L1 (needs endpoint): ComputerUseLoop asks the central provider for the next action
given a screenshot (base64) + page text; acts via Playwright; VERIFIES after each act.
Safety rails are harness-style: step cap, allow-listed actions only, verify step.
Real model calls fail loudly until the endpoint exists (STUCK.md) — no fake decisions.
Run: .venv/bin/python ComputerUse/computer_use.py
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Playwright"))
from shared.llm_provider import get_provider  # noqa: E402

from playwright.sync_api import sync_playwright  # noqa: E402

ALLOWED_ACTIONS = {"fill", "click", "finish"}


def act_on_page(page, action: dict) -> str:
    """Execute one allow-listed action. Returns what the page now shows (verify)."""
    kind = action.get("action")
    print(f"[cu] act kind={kind} target={action.get('selector')!r} value={action.get('value')!r}")
    if kind not in ALLOWED_ACTIONS:
        raise ValueError(f"action {kind!r} not allow-listed; allowed={sorted(ALLOWED_ACTIONS)}")
    if kind == "fill":
        page.fill(action["selector"], action["value"])
    elif kind == "click":
        page.click(action["selector"])
    shown = page.text_content("body") or ""
    print(f"[cu] verify body[:120]={shown[:120]!r}")
    return shown


class ComputerUseLoop:
    def __init__(self, max_steps: int = 6):
        self.max_steps = max_steps

    def decide(self, page) -> dict:
        """Provider decider: screenshot + body text in, one JSON action out."""
        shot_b64 = base64.b64encode(page.screenshot()).decode()
        print(f"[cu] screenshot captured ({len(shot_b64)} b64 chars) for grounding")
        body = (page.text_content("body") or "")[:1500]
        # Text-grounded variant: the provider this repo targets is text-first.
        # An image-capable adapter would attach shot_b64 as an image part here instead.
        prompt = [{"role": "user", "content":
                   "You control a browser. Reply ONLY with JSON action: "
                   '{"action": "fill"|"click"|"finish", "selector": "#id", "value": "...", "why": "..."}.\n'
                   f"Page text:\n{body}"}]
        raw = get_provider().chat(prompt)
        print(f"[cu] provider decided: {raw}")
        return json.loads(raw)

    def run(self, page, goal: str) -> str:
        print(f"[cu] goal={goal!r}")
        for step in range(1, self.max_steps + 1):
            action = self.decide(page)
            print(f"[cu] step {step}: {action}")
            if action.get("action") == "finish":
                print("[cu] FINISH")
                return action.get("why", "done")
            act_on_page(page, action)
        return f"stopped: max_steps={self.max_steps} without finish"


def scripted_demo() -> None:
    """L0: the same fill/click/verify steps, hard-coded. No model involved."""
    from browser_demo import PAGE
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(PAGE)
        print("[cu] L0 scripted steps (compare decide() in ComputerUseLoop):")
        act_on_page(page, {"action": "fill", "selector": "#city", "value": "Tokyo"})
        act_on_page(page, {"action": "click", "selector": "#go"})
        browser.close()


if __name__ == "__main__":
    scripted_demo()
    print("\nL1 provider loop needs the endpoint — bookkeeping only here:")
    print("[cu] ComputerUseLoop.decide() calls shared/llm_provider.py; see repo STUCK.md")

"""LLM_Ask_Question — teach the system to ask back instead of assuming.

Core loop (ClarifyLoop):
  parse request -> fill known slots -> mark missing/ambiguous -> ask-vs-assume decision
  -> ask ONE question (with options + why) -> fold answer in -> repeat (bounded rounds)
  -> proceed, disclosing any assumptions still made.

The ask/assume decision is an explicit cost judgement, printed every round:
  wrong-assumption cost high / irreversible  -> ASK
  cheap + reversible                         -> assume, disclose, proceed
L0 slot-filling is rule-based Python (runs anywhere). L1 uses the central provider
to propose questions (needs endpoint — STUCK.md). The responder in demos is a
caller-supplied function: in the notebook it is a scripted *demo user*, labelled as such.
Run: .venv/bin/python LLM_Ask_Question/clarify.py
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@dataclass
class Slot:
    name: str
    question: str
    options: list[str] = field(default_factory=list)
    why: str = ""
    cost_of_wrong: int = 3          # 1 cheap/reversible .. 3 expensive/irreversible
    ask_cost: int = 1               # interruption cost


@dataclass
class Question:
    slot: str
    text: str
    options: list[str]
    why: str


def decide(slot: Slot) -> str:
    """The ask-vs-assume matrix, as one honest function."""
    verdict = "ASK" if slot.cost_of_wrong > slot.ask_cost else "ASSUME+DISCLOSE"
    print(f"[clarify] slot={slot.name} cost_of_wrong={slot.cost_of_wrong} ask_cost={slot.ask_cost} -> {verdict}")
    return verdict


class ClarifyLoop:
    def __init__(self, slots: list[Slot], responder, max_rounds: int = 3, assume_by_default: dict | None = None):
        self.slots = slots
        self.responder = responder      # callable(Question) -> str|None ; None = "just pick"
        self.max_rounds = max_rounds
        self.assume_by_default = assume_by_default or {}
        self.known: dict[str, str] = {}
        self.assumptions: list[str] = []

    def run(self, request: str, filled: dict | None = None) -> dict:
        print(f"[clarify] request={request!r}")
        self.known = dict(filled or {})
        print(f"[clarify] slots pre-filled from request/context: {self.known}")
        rounds = 0
        while rounds < self.max_rounds:
            missing = [s for s in self.slots if s.name not in self.known]
            if not missing:
                break
            slot = missing[0]           # ONE question per round, highest-value slot first
            if decide(slot) == "ASSUME+DISCLOSE" and slot.name in self.assume_by_default:
                self.known[slot.name] = self.assume_by_default[slot.name]
                self.assumptions.append(f"{slot.name} assumed = {self.known[slot.name]!r} (tell me to change it)")
                print(f"[clarify] assumed {slot.name}={self.known[slot.name]!r}")
                continue
            q = Question(slot.name, slot.question, slot.options, slot.why)
            print(f"[clarify] ASK ({slot.why}) {q.text} options={q.options}")
            rounds += 1
            answer = self.responder(q)
            if answer is None:          # user said "just pick"
                answer = self.assume_by_default.get(slot.name, q.options[0] if q.options else "")
                self.assumptions.append(f"{slot.name} picked for you = {answer!r}")
                print(f"[clarify] user deferred; picked {answer!r}")
            self.known[slot.name] = answer
            print(f"[clarify] answer folded in: {slot.name}={answer!r}")
        still = [s.name for s in self.slots if s.name not in self.known]
        print(f"[clarify] done rounds={rounds} known={self.known} still_missing={still} assumptions={self.assumptions}")
        return {"known": self.known, "assumptions": self.assumptions, "still_missing": still}


def extract_slots_by_rules(text: str) -> dict:
    """L0 slot extraction without a model: numbers and quoted strings."""
    found = {}
    m = re.search(r"\b(\d+)\b", text)
    if m:
        found["count"] = m.group(1)
    m = re.search(r'"([^"]+)"', text)
    if m:
        found["name"] = m.group(1)
    print(f"[clarify] rule extraction from {text!r} -> {found}")
    return found


def explore_before_asking(paths: list[str], needle: str) -> list[str]:
    """The coding-platform trick: read the environment first, ask only what it cannot answer."""
    hits = []
    for p in paths:
        for i, line in enumerate(Path(p).read_text().splitlines(), 1):
            if needle.lower() in line.lower():
                hits.append(f"{p}:{i}: {line.strip()}")
    print(f"[clarify] explored {paths} for {needle!r} -> {len(hits)} hit(s); ask only about what these cannot answer")
    for h in hits[:5]:
        print(f"[clarify]   {h}")
    return hits


if __name__ == "__main__":
    slots = [
        Slot("action", "Fix the login bug how — reset the password flow, or stop the session expiring?",
             ["reset password flow", "fix session expiry"], "two different code paths; guessing rewrites the wrong one", cost_of_wrong=3),
        Slot("tone", "Formal or casual tone?", ["formal", "casual"], "cheap and reversible", cost_of_wrong=1),
    ]
    answers = {"action": "fix session expiry"}
    loop = ClarifyLoop(slots, responder=lambda q: answers.get(q.slot),
                       assume_by_default={"tone": "formal"})
    result = loop.run("fix the login", filled=extract_slots_by_rules("fix the login"))
    print("\nfinal:", result)

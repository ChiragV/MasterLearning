"""Agent_Harness — the scaffold that runs an agent safely and repeatably.

The model proposes; the harness decides what is allowed to happen.
Per step: decider proposes -> [harness] permission check -> budget check ->
(optional human approval hook) -> tool runs -> result logged to JSONL + checkpointed.
L0 wraps ../Agent_Loop with a Python decider (runs anywhere). Provider-backed
deciders plug in unchanged (needs endpoint — STUCK.md).
Distinct from ../EVAL's eval harness: this harness RUNS agents, that one TESTS them.
Run: .venv/bin/python Agent_Harness/agent_harness.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from Agent_Loop.agent_loop import Action, AgentLoop, python_decider_plan  # noqa: E402
from AI_Tool_calling.tools import dispatch  # noqa: E402

HERE = Path(__file__).resolve().parent


class HarnessBlocked(RuntimeError):
    pass


class AgentHarness:
    def __init__(self, permissions: dict | None = None, max_steps: int = 10,
                 token_budget: int = 100_000, approve=None, log_path: Path | None = None):
        """permissions: tool -> 'allow' | 'ask' | 'deny'. Default: allow.
        approve: callable(action)->bool for 'ask' tools (human-in-the-loop hook)."""
        self.permissions = permissions or {}
        self.max_steps = max_steps
        self.token_budget = token_budget
        self.approve = approve
        self.log_path = log_path or HERE / "steps.jsonl"
        self.spent_tokens = 0
        self.step_no = 0

    def _log(self, record: dict):
        record["ts"] = time.time()
        with open(self.log_path, "a") as f:
            f.write(json.dumps(record) + "\n")

    def check(self, action: Action) -> bool:
        mode = self.permissions.get(action.name, "allow")
        print(f"[harness] step {self.step_no}: permission[{action.name}]={mode}")
        if mode == "deny":
            print(f"[harness] BLOCKED {action.name} (deny)")
            self._log({"step": self.step_no, "blocked": action.name, "mode": mode})
            return False
        if mode == "ask":
            ok = self.approve(action) if self.approve else False
            print(f"[harness] approval for {action.name} -> {ok}")
            self._log({"step": self.step_no, "asked": action.name, "approved": ok})
            return bool(ok)
        return True

    def run(self, task: str, decider=None) -> str:
        """Run AgentLoop, but route every tool call through check() first.
        Implementation: wrap dispatch by monkey-checking inside a decider wrapper
        is fragile, so we re-run the loop manually using AgentLoop's decider protocol
        with a pre-step hook via a guarded decider."""
        inner = AgentLoop(decider=decider or python_decider_plan(), max_steps=self.max_steps)
        orig_decider = inner.decider

        def guarded(history):
            action = orig_decider(history)
            if action.kind == "call":
                self.step_no += 1
                est = len(json.dumps(history)) // 4
                self.spent_tokens += est
                if self.spent_tokens > self.token_budget:
                    print(f"[harness] BUDGET STOP tokens~{self.spent_tokens} > {self.token_budget}")
                    self._log({"step": self.step_no, "budget_stop": True})
                    return Action(kind="finish", value=f"stopped by harness: token budget exceeded (~{self.spent_tokens})")
                if not self.check(action):
                    self._log({"step": self.step_no, "action": action.name, "result": "blocked"})
                    return Action(kind="finish", value=f"stopped by harness: {action.name} not permitted")
            return action

        inner.decider = guarded
        print(f"[harness] run task={task!r} permissions={self.permissions} budget={self.token_budget}")
        result = inner.run(task)
        self._log({"task": task, "final": result, "tokens_approx": self.spent_tokens})
        self.save_checkpoint({"task": task, "result": result, "step": self.step_no})
        print(f"[harness] done result={result!r} tokens~{self.spent_tokens} log={self.log_path}")
        return result

    def save_checkpoint(self, state: dict):
        path = HERE / "checkpoint.json"
        path.write_text(json.dumps(state, indent=1))
        print(f"[harness] checkpoint saved -> {path.name}: {state}")

    def load_checkpoint(self) -> dict | None:
        path = HERE / "checkpoint.json"
        return json.loads(path.read_text()) if path.exists() else None


if __name__ == "__main__":
    print("== allowed run ==")
    print(AgentHarness().run("make it 42 using add"))
    print("\n== denied tool ==")
    print(AgentHarness(permissions={"add": "deny"}).run("make it 42 using add"))
    print("\n== ask-first with approval hook ==")
    print(AgentHarness(permissions={"add": "ask"},
                       approve=lambda a: print(f"[human] approve {a.name}{a.arguments}? -> yes") or True
                       ).run("make it 42 using add"))
    print("\n== tiny budget ==")
    print(AgentHarness(token_budget=5).run("make it 42 using add"))

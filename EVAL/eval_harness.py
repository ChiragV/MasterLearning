"""EVAL core: a reusable test harness for model/tool outputs.

Cases in, checks applied, verdicts printed with reasons, report out (table + JSON).
Checkers: exact, contains, regex (deterministic — run anywhere) and llm_judge
(central provider, needs endpoint — STUCK.md). This harness TESTS systems;
../Agent_Harness RUNS them. Reused by RAGAs comparisons and the capstone.
Run: .venv/bin/python EVAL/eval_harness.py
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
HERE = Path(__file__).resolve().parent


@dataclass
class Case:
    id: str
    input: str
    fn: object                                   # callable(str) -> str  (system under test)
    check: str = "contains"                    # exact | contains | regex | llm_judge
    expected: str = ""
    rubric: str = ""


@dataclass
class Verdict:
    case_id: str
    passed: bool
    reason: str
    output: str = ""


def deterministic_check(case: Case, output: str) -> Verdict:
    if case.check == "exact":
        ok = output.strip() == case.expected.strip()
        return Verdict(case.id, ok, f"exact match expected={case.expected!r}", output)
    if case.check == "contains":
        ok = case.expected.lower() in output.lower()
        return Verdict(case.id, ok, f"contains {case.expected!r}: {ok}", output)
    if case.check == "regex":
        ok = re.search(case.expected, output) is not None
        return Verdict(case.id, ok, f"regex {case.expected!r}: {ok}", output)
    raise ValueError(f"unknown deterministic check {case.check}")


def llm_judge(case: Case, output: str) -> Verdict:
    """Judge via central provider. Unavailable endpoint raises — never a silent pass."""
    from shared.llm_provider import get_provider

    prompt = [
        {"role": "system", "content": "You are a strict grader. Reply ONLY JSON {\"pass\": bool, \"reason\": str}."},
        {"role": "user", "content": f"Rubric: {case.rubric}\nInput: {case.input}\nOutput: {output}"},
    ]
    raw = get_provider().chat(prompt)
    parsed = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
    return Verdict(case.id, bool(parsed["pass"]), f"llm judge: {parsed.get('reason')}", output)


def run_suite(cases: list[Case], report_path: Path | None = None) -> list[Verdict]:
    verdicts: list[Verdict] = []
    for case in cases:
        print(f"[eval] case {case.id}: input={case.input!r} check={case.check}")
        try:
            output = str(case.fn(case.input))
        except Exception as e:
            verdicts.append(Verdict(case.id, False, f"system raised: {e}"))
            print(f"[eval]   FAIL (raised) {e}")
            continue
        try:
            v = llm_judge(case, output) if case.check == "llm_judge" else deterministic_check(case, output)
        except Exception as e:
            v = Verdict(case.id, False, f"checker unavailable: {e}", output)
        verdicts.append(v)
        print(f"[eval]   -> {'PASS' if v.passed else 'FAIL'} {v.reason} output={output[:80]!r}")
    passed = sum(v.passed for v in verdicts)
    print(f"[eval] RESULT {passed}/{len(verdicts)} passed")
    if report_path:
        report_path.write_text(json.dumps([v.__dict__ for v in verdicts], indent=1))
        print(f"[eval] report -> {report_path}")
    return verdicts


def weather_system(text: str) -> str:
    """System under test for the demo suite: the real tool from AI_Tool_calling."""
    sys.path.insert(0, str(HERE.parent))
    from AI_Tool_calling.tools import get_weather
    city = next((c for c in ("Paris", "Tokyo", "London") if c.lower() in text.lower()), "")
    return get_weather(city) if city else "no city recognised"


if __name__ == "__main__":
    cases = [
        Case("w1", "weather in Paris?", weather_system, "contains", "18C"),
        Case("w2", "weather in Tokyo?", weather_system, "regex", r"\d+C, clear"),
        Case("w3", "weather in Madrid?", weather_system, "exact", "no data for 'Madrid'"),
        Case("w4", "weather in Paris, friendly tone", weather_system, "llm_judge",
             rubric="Output is friendly and mentions the temperature."),
        Case("w5", "weather in London", lambda t: "", "contains", "cloudy"),  # deliberate failure
    ]
    run_suite(cases, HERE / "last_report.json")

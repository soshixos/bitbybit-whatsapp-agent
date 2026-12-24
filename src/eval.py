"""Evaluation harness — messy-conversation tests.

Runs every case in data/conversations/eval_cases.json through
agent.handle_message and checks intent + must_contain / must_not_contain.
This is the 'make it reliable' part of the job: test messy conversations,
debug failed actions, know when to hand off.
"""
import json
from pathlib import Path
try:
    from .agent import handle_message
except ImportError:
    from agent import handle_message

BASE = Path(__file__).resolve().parent.parent

def run_eval():
    cases = json.loads((BASE/"data/conversations/eval_cases.json").read_text())
    results, passed = [], 0
    for c in cases:
        out = handle_message(c["input"])
        reply = out["reply"]
        fails = []
        if out["intent"] != c["expected_intent"]:
            fails.append(f"intent {out['intent']} != {c['expected_intent']}")
        for s in c["must_contain"]:
            if s.lower() not in reply.lower() and s not in reply:
                # allow numeric check without exact case
                if s not in reply:
                    fails.append(f"missing '{s}'")
        for s in c["must_not_contain"]:
            if s.lower() in reply.lower():
                fails.append(f"forbidden '{s}' present")
        ok = not fails
        passed += int(ok)
        results.append({"id": c["id"], "input": c["input"], "expected": c["expected_intent"], "got": out["intent"], "handoff": out["handoff"], "pass": ok, "fails": fails, "reply_preview": reply[:180]})
    return {"total": len(cases), "passed": passed, "failed": len(cases)-passed, "pass_rate": round(passed/len(cases), 3), "results": results}

if __name__ == "__main__":
    r = run_eval()
    print(json.dumps(r, indent=2, ensure_ascii=False))

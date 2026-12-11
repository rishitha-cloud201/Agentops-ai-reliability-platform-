"""Run labeled offline policy fixtures and report exact-match metrics."""
import json
from pathlib import Path
from .engine import execute

def evaluate():
    cases = json.loads((Path(__file__).resolve().parents[1] / "evals/cases.json").read_text())
    rows = []
    for case in cases:
        result = execute(case["tool"], case["target"])
        passed = result["status"] == case["expected_status"] and result["evidence"] == case["expected_evidence"]
        rows.append({"id": case["id"], "passed": passed, "actual": result["status"]})
    return {"total": len(rows), "passed": sum(r["passed"] for r in rows), "cases": rows}

if __name__ == "__main__":
    report = evaluate()
    print(json.dumps(report, indent=2))
    raise SystemExit(report["passed"] != report["total"])

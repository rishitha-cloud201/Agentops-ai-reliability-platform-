"""Deterministic policy harness; no external actions or LLM calls."""
from dataclasses import dataclass
from time import perf_counter
from uuid import uuid4

@dataclass(frozen=True)
class Tool:
    name: str
    sensitive: bool = False

TOOLS = {"lookup": Tool("lookup"), "restart": Tool("restart", True)}
KNOWLEDGE = {"api": "API health is normal.", "database": "Database latency is elevated."}

def execute(tool: str, target: str) -> dict:
    start = perf_counter()
    result = {"run_id": str(uuid4()), "tool": tool, "target": target,
              "status": "denied", "evidence": [], "output": ""}
    if tool not in TOOLS:
        result["output"] = "Tool is not allowlisted."
    elif TOOLS[tool].sensitive:
        result.update(status="approval_required", output="Sensitive action blocked; authenticated approval is not implemented.")
    elif target not in KNOWLEDGE:
        result.update(status="not_found", output="No evidence found.")
    else:
        result.update(status="success", output=KNOWLEDGE[target], evidence=[f"fixture:{target}"])
    result["latency_ms"] = round((perf_counter() - start) * 1000, 3)
    return result

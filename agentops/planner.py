"""Untrusted model proposals are validated before reaching the tool engine."""
import json
from typing import Literal, Protocol
from pydantic import BaseModel, ConfigDict, ValidationError
from .engine import execute

class Proposal(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    tool: Literal["lookup", "restart"]

class Planner(Protocol):
    def propose(self, incident: str) -> str: ...

def _unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def plan_and_execute(planner: Planner, incident: str, target: str) -> dict:
    """The model cannot change the caller-selected target or bypass policy."""
    try:
        raw = planner.propose(incident)
    except Exception:
        return {"status": "planner_unavailable", "trace": []}
    try:
        proposal = Proposal.model_validate(json.loads(raw, object_pairs_hook=_unique_object))
    except (ValueError, TypeError, RecursionError, ValidationError):
        return {"status": "invalid_plan", "trace": []}
    result = execute(proposal.tool, target)
    return {"status": result["status"], "trace": [result]}

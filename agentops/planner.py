"""Untrusted model proposals are validated before reaching the tool engine."""
from typing import Literal, Protocol
from pydantic import BaseModel, ConfigDict, ValidationError
from .engine import execute

class Proposal(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    tool: Literal["lookup", "restart"]

class Planner(Protocol):
    def propose(self, incident: str) -> str: ...

def plan_and_execute(planner: Planner, incident: str, target: str) -> dict:
    """The model cannot change the caller-selected target or bypass policy."""
    try:
        proposal = Proposal.model_validate_json(planner.propose(incident))
    except ValidationError:
        return {"status": "invalid_plan", "trace": []}
    except Exception:
        return {"status": "planner_unavailable", "trace": []}
    result = execute(proposal.tool, target)
    return {"status": result["status"], "trace": [result]}

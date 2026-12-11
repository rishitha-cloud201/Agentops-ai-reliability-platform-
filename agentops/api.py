from fastapi import FastAPI
from pydantic import BaseModel, Field
from .engine import execute

app = FastAPI(title="AgentOps Reliability Lab", version="0.1.0")

class Request(BaseModel):
    tool: str = Field(min_length=1, max_length=64)
    target: str = Field(min_length=1, max_length=128)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/execute")
def run(request: Request):
    return execute(request.tool, request.target)


from typing import Literal
from .workflow import workflow

class IncidentRequest(BaseModel):
    target: str = Field(min_length=1, max_length=128)
    requested_action: Literal["inspect", "restart"] = "inspect"

@app.post("/api/incidents/investigate")
def investigate(request: IncidentRequest):
    return workflow.invoke(request.model_dump())

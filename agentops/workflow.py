"""Bounded LangGraph incident workflow with deterministic offline planning."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from .engine import execute

class Incident(TypedDict, total=False):
    target: str
    requested_action: str
    trace: list[dict]
    summary: str

def investigate(state: Incident):
    result = execute("lookup", state["target"])
    return {"trace": [result]}

def policy(state: Incident):
    if state.get("requested_action") == "restart":
        return {"trace": state["trace"] + [execute("restart", state["target"])]}
    return {}

def summarize(state: Incident):
    evidence = state["trace"][0]
    summary = evidence["output"]
    if len(state["trace"]) > 1:
        summary += " " + state["trace"][-1]["output"]
    return {"summary": summary}

builder = StateGraph(Incident)
builder.add_node("investigate", investigate)
builder.add_node("policy", policy)
builder.add_node("summarize", summarize)
builder.add_edge(START, "investigate")
builder.add_edge("investigate", "policy")
builder.add_edge("policy", "summarize")
builder.add_edge("summarize", END)
workflow = builder.compile()

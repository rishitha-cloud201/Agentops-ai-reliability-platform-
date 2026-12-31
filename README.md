# AgentOps — AI Agent Reliability Platform

**Status: Active development**

[![Reliability checks](https://github.com/rishitha-cloud201/Agentops-ai-reliability-platform-/actions/workflows/ci.yml/badge.svg)](https://github.com/rishitha-cloud201/Agentops-ai-reliability-platform-/actions/workflows/ci.yml)

An independent, AI-assisted portfolio project exploring how to evaluate and constrain tool-using AI agents. The initial milestone is an offline deterministic policy harness, not an autonomous LLM agent.

## Quick start

```sh
pip install -r requirements.txt
python -m pytest -q
python -m agentops.evaluate
uvicorn agentops.api:app
```

Open http://localhost:8000/docs. POST /api/execute with {"tool":"lookup","target":"api"} to retrieve synthetic evidence. The restart tool is always blocked pending a future authenticated approval system. No real infrastructure actions are performed.

## Architecture

Request → FastAPI validation → tool allowlist and sensitivity policy → synthetic evidence or denial → structured result with run ID and latency.

## Evaluation

Four labeled fixtures test successful lookup, missing evidence, restricted action and unknown tool. The evaluator reports exact-match policy and evidence results. These are deterministic contract tests, not a measure of LLM intelligence or hallucination rates.

## Roadmap

- [x] Offline policy harness, API and evaluation fixtures
- [x] Automated CI configuration
- [x] Deterministic LangGraph workflow
- [ ] Live LLM tool selection (optional local adapter; live verification pending)
- [x] Local read-only MCP server and offline transport test
- [ ] Integrate retrieved runbooks into planner
- [ ] Authenticated human approval and audit storage
- [ ] Evaluation of model behavior and prompt injection
- [ ] React dashboard, PostgreSQL and OpenTelemetry
- [ ] Docker and deployment validation

No credentials or paid services are required for the initial milestone. Do not expose this unauthenticated prototype publicly.

## Incident investigation workflow

A bounded LangGraph workflow now orchestrates evidence lookup, policy enforcement and incident summarization using synthetic fixtures. Run `python -m pytest tests/test_workflow.py`. This milestone uses deterministic routing, not a live language model. Restricted actions remain blocked. The initial workflow CI passed ([run 48827766031](https://github.com/rishitha-cloud201/Agentops-ai-reliability-platform-/actions/runs/48827766031)).

## Model proposal boundary

`agentops.planner.plan_and_execute` accepts an injected planner and validates its JSON tool proposal before invoking the existing policy engine. Unknown tools, extra fields (including target or approval overrides), malformed output and provider failures fail closed. The caller controls the target. Tests use offline fake planners; no live model provider or API integration is included in this milestone.

## Optional local model adapter

The Ollama-compatible adapter is opt-in and uses the existing validated planner boundary. No server is started and no model is downloaded by this project. If you already have a local Ollama server and a model installed, you can explicitly run the following with synthetic input (replace the model name):

```python
import httpx
from agentops.providers import LocalModelPlanner
from agentops.planner import plan_and_execute

with httpx.Client(trust_env=False) as client:
    planner = LocalModelPlanner(client, "your-installed-model", timeout=10)
    print(plan_and_execute(planner, "Investigate latency", "database"))
```

The endpoint is fixed to loopback, redirects are disabled, and HTTP timeouts and generation length are bounded. The caller should use a client with environment proxies disabled as shown. HTTP failures fail closed; model proposals still cannot change the target or authorize restarts. The API and deterministic workflow remain unchanged. Offline tests use HTTPX MockTransport; live inference has not been verified. HTTPX timeouts apply to network operations, not a strict total execution deadline.

## Local read-only MCP interface

Run `python -m agentops.mcp_server` as a subprocess from an MCP client using stdio transport. The server exposes only the `lookup` tool with a string `target` argument (for example, `api` or `database`). It delegates to the existing policy engine and returns synthetic evidence. No restart tool, network listener, credentials or external infrastructure access is provided. The existing API and planner do not yet consume MCP tools. Run `python -m pytest tests/test_mcp_server.py -q` to check registration and fixture behavior. The offline stdio roundtrip test (`python -m pytest tests/test_mcp_stdio.py -q`) passed main-branch CI ([run 29](https://github.com/rishitha-cloud201/Agentops-ai-reliability-platform-/actions/runs/51802118397)).

## Offline runbook retrieval

`agentops.retrieval.retrieve(query, limit=2)` returns immutable synthetic runbooks with stable evidence IDs, ranked by distinct case-insensitive token overlap. Unmatched queries return no evidence. This is lexical retrieval, not semantic search or a complete RAG pipeline; it does not authorize actions or feed the planner yet. No embeddings, credentials or network services are required. Run `python -m pytest tests/test_retrieval.py -q`.

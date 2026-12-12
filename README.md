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
- [ ] LangGraph and live LLM tool selection
- [ ] MCP integration
- [ ] Authenticated human approval and audit storage
- [ ] Evaluation of model behavior and prompt injection
- [ ] React dashboard, PostgreSQL and OpenTelemetry
- [ ] Docker and deployment validation

No credentials or paid services are required for the initial milestone. Do not expose this unauthenticated prototype publicly.

## Incident investigation workflow

A bounded LangGraph workflow now orchestrates evidence lookup, policy enforcement and incident summarization using synthetic fixtures. Run `python -m pytest tests/test_workflow.py`. This milestone uses deterministic routing, not a live language model. Restricted actions remain blocked. The initial workflow CI passed ([run 48827766031](https://github.com/rishitha-cloud201/Agentops-ai-reliability-platform-/actions/runs/48827766031)).

## Model proposal boundary

`agentops.planner.plan_and_execute` accepts an injected planner and validates its JSON tool proposal before invoking the existing policy engine. Unknown tools, extra fields (including target or approval overrides), malformed output and provider failures fail closed. The caller controls the target. Tests use offline fake planners; no live model provider or API integration is included in this milestone.

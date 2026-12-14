import httpx
import pytest
import json
from agentops.providers import LocalModelPlanner
from agentops.planner import plan_and_execute

def run(handler):
    with httpx.Client(transport=httpx.MockTransport(handler), trust_env=False) as client:
        return plan_and_execute(LocalModelPlanner(client, "test-model"), "Investigate latency", "database")

def test_local_provider_lookup():
    def handler(request):
        assert str(request.url) == "http://127.0.0.1:11434/api/chat"
        body = json.loads(request.content)
        assert body["model"] == "test-model"
        assert body["stream"] is False
        assert body["messages"][-1]["content"] == "Investigate latency"
        return httpx.Response(200, json={"message": {"content": '{"tool":"lookup"}'}})
    assert run(handler)["trace"][0]["evidence"] == ["fixture:database"]

@pytest.mark.parametrize("proposal,status", [
    ('{"tool":"restart"}', "approval_required"),
    ('{"tool":"lookup","target":"api"}', "invalid_plan"),
    ('not json', "invalid_plan"),
])
def test_provider_cannot_bypass_policy(proposal, status):
    assert run(lambda req: httpx.Response(200, json={"message":{"content":proposal}}))["status"] == status

@pytest.mark.parametrize("status", [302, 429, 500])
def test_http_failure(status):
    assert run(lambda req: httpx.Response(status, headers={"Location":"https://example.invalid"})) == {"status":"planner_unavailable","trace":[]}

def test_timeout():
    def handler(request):
        raise httpx.ReadTimeout("timeout", request=request)
    assert run(handler) == {"status":"planner_unavailable","trace":[]}

def test_invalid_response_shape():
    assert run(lambda req: httpx.Response(200, json={"message":{}}))["status"] == "planner_unavailable"

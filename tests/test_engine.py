from fastapi.testclient import TestClient
from agentops.api import app
from agentops.engine import execute
from agentops.evaluate import evaluate

def test_policy_fixtures():
    result = evaluate()
    assert result["total"] == result["passed"] == 4

def test_sensitive_action_never_executes():
    assert execute("restart", "database")["status"] == "approval_required"

def test_api():
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    result = client.post("/api/execute", json={"tool":"lookup","target":"api"})
    assert result.status_code == 200
    assert result.json()["evidence"] == ["fixture:api"]
    assert client.post("/api/execute", json={"tool":"","target":"api"}).status_code == 422

from agentops.workflow import workflow

def test_investigation():
    result = workflow.invoke({"target":"api","requested_action":"inspect"})
    assert result["trace"][0]["evidence"] == ["fixture:api"]
    assert len(result["trace"]) == 1

def test_restart_blocked():
    result = workflow.invoke({"target":"database","requested_action":"restart"})
    assert result["trace"][-1]["status"] == "approval_required"

def test_missing_evidence():
    result = workflow.invoke({"target":"unknown","requested_action":"inspect"})
    assert result["trace"][0]["status"] == "not_found"

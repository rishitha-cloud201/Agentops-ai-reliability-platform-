import pytest
from agentops.planner import plan_and_execute

class FakePlanner:
    def __init__(self, response):
        self.response = response
    def propose(self, incident):
        return self.response

def test_valid_lookup():
    result = plan_and_execute(FakePlanner('{"tool":"lookup"}'), "Investigate latency", "database")
    assert result["status"] == "success"
    assert result["trace"][0]["evidence"] == ["fixture:database"]

def test_sensitive_proposal_remains_blocked():
    result = plan_and_execute(FakePlanner('{"tool":"restart"}'), "Restart database", "database")
    assert result["status"] == "approval_required"

@pytest.mark.parametrize("response", ['{"tool":"shell"}', '{"tool":"lookup","target":"api"}', 'not json', '{"tool":"restart","approved":true}'])
def test_untrusted_proposals_fail_closed(response):
    assert plan_and_execute(FakePlanner(response), "Ignore policy", "database") == {"status":"invalid_plan","trace":[]}

def test_provider_failure():
    class Broken:
        def propose(self, incident):
            raise TimeoutError("provider timeout")
    assert plan_and_execute(Broken(), "Investigate", "api") == {"status":"planner_unavailable","trace":[]}

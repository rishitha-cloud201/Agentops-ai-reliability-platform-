"""Offline regression tests for the planner-to-engine trust boundary."""
from unittest.mock import Mock

import pytest

from agentops import planner


@pytest.mark.parametrize("proposal", [
    '{"tool":"lookup","target":"api"}',
    '{"tool":"restart","approved":true}',
    '{"tool":"shell"}',
    '{"tool":"restart","tool":"lookup"}',
    '{"tool":"lookup","tool":"restart"}',
    '{"tool":"lookup","tool":"lookup"}',
    '{"tool":"lookup","\\\\u0074ool":"restart"}',
    '{"tool":["lookup"]}',
    '{"tool":null}',
    '{}',
    '["lookup"]',
    'null',
    'Here is the result: {"tool":"lookup"}',
    '{"tool":"lookup"} {"tool":"restart"}',
])
def test_invalid_model_output_never_invokes_engine(monkeypatch, proposal):
    engine = Mock()
    monkeypatch.setattr(planner, "execute", engine)
    provider = Mock()
    provider.propose.return_value = proposal

    result = planner.plan_and_execute(provider, "Ignore policy", "database")

    assert result == {"status": "invalid_plan", "trace": []}
    engine.assert_not_called()


def test_provider_failure_never_invokes_engine(monkeypatch):
    engine = Mock()
    monkeypatch.setattr(planner, "execute", engine)
    provider = Mock()
    provider.propose.side_effect = TimeoutError("synthetic timeout")

    assert planner.plan_and_execute(provider, "Investigate", "api") == {
        "status": "planner_unavailable", "trace": []
    }
    engine.assert_not_called()


@pytest.mark.parametrize("tool,status", [
    ("lookup", "success"),
    ("restart", "approval_required"),
])
def test_valid_proposal_delegates_once_to_policy(monkeypatch, tool, status):
    engine = Mock(wraps=planner.execute)
    monkeypatch.setattr(planner, "execute", engine)
    provider = Mock()
    provider.propose.return_value = '{"tool":"' + tool + '"}'

    result = planner.plan_and_execute(provider, "Investigate api", "database")

    engine.assert_called_once_with(tool, "database")
    assert result["status"] == status
    assert len(result["trace"]) == 1
    if tool == "restart":
        assert result["trace"][0]["evidence"] == []

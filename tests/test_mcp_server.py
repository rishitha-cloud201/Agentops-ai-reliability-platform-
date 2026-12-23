import asyncio

from agentops.mcp_server import lookup, server


def test_only_read_only_tool_registered():
    tools = asyncio.run(server.list_tools())
    assert [tool.name for tool in tools] == ["lookup"]
    assert set(tools[0].inputSchema["properties"]) == {"target"}


def test_lookup_returns_fixture():
    result = lookup("api")
    assert result["status"] == "success"
    assert result["evidence"] == ["fixture:api"]


def test_unknown_target_cannot_trigger_action():
    result = lookup("restart")
    assert result["status"] == "not_found"
    assert result["tool"] == "lookup"
    assert result["evidence"] == []

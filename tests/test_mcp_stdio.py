"""Offline protocol integration test using the actual MCP subprocess."""
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def test_stdio_lookup_roundtrip():
    async def roundtrip():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "agentops.mcp_server"],
            cwd=str(Path(__file__).resolve().parents[1]),
        )
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                tools = await session.list_tools()
                assert [tool.name for tool in tools.tools] == ["lookup"]
                for target, status, evidence in [
                    ("api", "success", ["fixture:api"]),
                    ("restart", "not_found", []),
                ]:
                    result = await session.call_tool("lookup", {"target": target})
                    assert not result.isError
                    payload = result.structuredContent
                    if payload is None:
                        payload = json.loads(result.content[0].text)
                    assert payload["tool"] == "lookup"
                    assert payload["target"] == target
                    assert payload["status"] == status
                    assert payload["evidence"] == evidence

    asyncio.run(asyncio.wait_for(roundtrip(), timeout=30))

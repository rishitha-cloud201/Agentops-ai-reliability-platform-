"""Local, read-only MCP interface to the synthetic policy harness."""
from mcp.server.fastmcp import FastMCP
from .engine import execute

server = FastMCP("AgentOps synthetic diagnostics")


@server.tool()
def lookup(target: str) -> dict:
    """Retrieve synthetic diagnostic evidence for a target; no external actions."""
    return execute("lookup", target)


if __name__ == "__main__":
    server.run(transport="stdio")

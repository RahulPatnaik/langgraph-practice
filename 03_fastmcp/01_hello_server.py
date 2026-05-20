"""
Lesson 3.1 — A minimal FastMCP server.

What you'll learn:
  - How to define an MCP server with FastMCP
  - The @mcp.tool decorator (looks just like LangChain's @tool!)
  - How to run the server over stdio (the simplest transport)

Run (this will block — it's a long-running server):
  uv run python 03_fastmcp/01_hello_server.py

You won't see much output because stdio servers communicate via JSON-RPC on
stdin/stdout, NOT human-readable text. Stop with Ctrl+C.

To actually USE this server, you'd point an MCP client at it (Claude Desktop,
Cursor, etc.) or call it from Python — see Lesson 3.3 for the latter.
"""
from fastmcp import FastMCP

# Create the server. The string is its display name.
mcp = FastMCP("hello-server")


# Define a tool. The docstring becomes the description the LLM sees.
# Type hints become the JSON Schema for arguments.
@mcp.tool
def add(a: int, b: int) -> int:
    """Add two integers and return the sum."""
    return a + b


@mcp.tool
def reverse(text: str) -> str:
    """Reverse a string."""
    return text[::-1]


if __name__ == "__main__":
    # mcp.run() defaults to the stdio transport — the standard way MCP clients
    # like Claude Desktop launch your server as a subprocess.
    # Other options: mcp.run(transport="http", port=8000) for HTTP.
    mcp.run()

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Add a tool that calls an HTTP endpoint (e.g., httpx.get an open API).
#   2. Run with `mcp.run(transport="http", port=8000)`, then visit
#      http://localhost:8000 to see the server respond.
# ─────────────────────────────────────────────

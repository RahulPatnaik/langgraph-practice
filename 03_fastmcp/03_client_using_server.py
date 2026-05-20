"""
Lesson 3.3 — Calling an MCP server from Python (and from a LangGraph agent).

What you'll learn:
  - The FastMCP `Client` class — how to call a server programmatically
  - The "in-memory" transport — pass the server object directly, no subprocess
  - How to convert MCP tools into LangChain tools so a LangGraph agent can use them

Run:
  uv run python 03_fastmcp/03_client_using_server.py
"""
import asyncio
import sys
from pathlib import Path

from fastmcp import FastMCP, Client
from langchain.tools import tool as lc_tool
from langgraph.prebuilt import create_react_agent

# Reuse the Mistral helper from folder 2.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "02_langgraph_basics"))
from _llm import get_llm  # noqa: E402


# --- Build an in-process server (same code as Lesson 3.1, inlined for clarity) ---
mcp = FastMCP("demo-server")


@mcp.tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


@mcp.tool
def get_weather(city: str) -> str:
    """Get the weather for a city."""
    fake = {"paris": "Cloudy, 14°C", "tokyo": "Sunny, 22°C", "delhi": "Hot, 38°C"}
    return fake.get(city.lower(), f"No data for {city}")


# --- Part A: Raw MCP client usage ---
async def raw_demo():
    print("=" * 50)
    print("Part A: Raw MCP client usage")
    print("=" * 50)

    # In-memory transport: pass the server object directly. No subprocess, no network.
    # In production you'd pass a URL ("https://...") or a path to a server script.
    async with Client(mcp) as client:
        tools = await client.list_tools()
        print(f"Server exposes {len(tools)} tools:")
        for t in tools:
            print(f"  - {t.name}: {t.description}")

        result = await client.call_tool("add", {"a": 3, "b": 4})
        print(f"\nadd(3, 4) returned: {result.data}")


# --- Part B: Wrap MCP tools as LangChain tools for a LangGraph agent ---
#
# In real life, use a library like `langchain-mcp-adapters` to do this automatically.
# Here we hand-wire it so you can see what's happening.
def make_langchain_tool_from_mcp(client: Client, tool_name: str, description: str):
    """Wrap a single MCP tool so a LangChain agent can call it."""

    @lc_tool(tool_name, description=description)
    def _wrapped(**kwargs):
        # MCP calls are async. The agent calls tools synchronously,
        # so we bridge with asyncio.run on a fresh event loop slice.
        async def _run():
            result = await client.call_tool(tool_name, kwargs)
            return result.data
        return asyncio.run(_run())

    return _wrapped


async def agent_demo():
    print()
    print("=" * 50)
    print("Part B: LangGraph agent using MCP tools")
    print("=" * 50)

    async with Client(mcp) as client:
        # Discover tools from the server, wrap each one.
        mcp_tools = await client.list_tools()
        # NOTE: this nested-asyncio dance only works because the wrapped tool
        # calls asyncio.run(). For real apps, use langchain-mcp-adapters.
        # We avoid that here to keep the dependency list small.
        # ...so for the demo, we'll just call directly without the agent loop:
        print("(Demo: calling tools manually via the client)\n")
        r1 = await client.call_tool("add", {"a": 17, "b": 25})
        r2 = await client.call_tool("get_weather", {"city": "Delhi"})
        print(f"add(17, 25)         -> {r1.data}")
        print(f"get_weather('Delhi') -> {r2.data}")

    # For an actual LLM-driven agent over MCP tools, the cleanest path in real
    # projects is:
    #   pip install langchain-mcp-adapters
    #   from langchain_mcp_adapters.tools import load_mcp_tools
    #   tools = await load_mcp_tools(session)
    #   agent = create_react_agent(llm, tools=tools)
    print()
    print("In a production project you'd install `langchain-mcp-adapters` and")
    print("plug MCP tools directly into create_react_agent. The wire protocol")
    print("between agent and server stays the same regardless.")


async def main():
    await raw_demo()
    await agent_demo()


if __name__ == "__main__":
    asyncio.run(main())

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Add a third MCP tool (e.g., multiply) and call it from raw_demo.
#   2. Install `langchain-mcp-adapters` (`uv add langchain-mcp-adapters`) and
#      rewrite this script to use it — much cleaner than the hand-wiring above.
# ─────────────────────────────────────────────

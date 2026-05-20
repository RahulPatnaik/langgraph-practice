"""
Lesson 2.5 — A tool-calling (ReAct) agent.

What you'll learn:
  - `create_react_agent` — the prebuilt agent that handles the LLM↔tools loop
  - This is the same loop you wrote by hand in Lesson 1.5, but managed for you
  - How to inspect every step the agent took

Run:
  uv run python 02_langgraph_basics/05_tool_calling_agent.py

"ReAct" = Reason + Act. The model alternates between reasoning steps and tool
calls until it has enough info to give a final answer.
"""
from langchain.tools import tool
# In LangChain 1.x the prebuilt ReAct agent moved here. The older
# `from langgraph.prebuilt import create_react_agent` still works but is deprecated.
from langchain.agents import create_agent

from _llm import get_llm


@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    fake = {"paris": "Cloudy, 14°C", "tokyo": "Sunny, 22°C", "delhi": "Hot, 38°C"}
    return fake.get(city.lower(), f"No data for {city}")


llm = get_llm()

# create_agent builds a graph like this:
#
#        START → agent ─┬─→ END           (no tool call needed)
#                       │
#                       └─→ tools → agent (tool requested; loop back)
#
# The "agent" node calls the LLM. A conditional edge inspects the response:
#   - if the LLM produced .tool_calls, route to "tools" node
#   - otherwise, route to END
# The "tools" node runs every requested tool, appends ToolMessages, loops back.
agent = create_agent(llm, tools=[add, get_weather])

result = agent.invoke(
    {"messages": [{"role": "user", "content": "What's 12 + 30, and the weather in Delhi?"}]}
)

# `result["messages"]` is the full trace: human, ai (with tool calls), tool, ai (final).
print("--- Full message trace ---")
for msg in result["messages"]:
    role = msg.type
    text = msg.content if msg.content else f"(tool_calls={getattr(msg, 'tool_calls', [])})"
    print(f"[{role}] {text}")

print()
print("--- Final answer ---")
print(result["messages"][-1].content)

# That's it. A working agent in ~5 lines of setup.
# This same agent is what powers most of your team's LangGraph code in production.

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Add a `system_prompt="You are concise."` argument to create_react_agent
#      and observe how it changes responses.
#   2. Ask something that needs TWO tool calls (math AND weather) and watch the
#      loop run twice in the trace.
# ─────────────────────────────────────────────

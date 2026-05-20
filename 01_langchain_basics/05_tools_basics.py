"""
Lesson 1.5 — Tools (function calling).

What you'll learn:
  - How to define a tool with the @tool decorator
  - How to "bind" tools to a model so it knows they exist
  - The two-step pattern: model decides → you execute → model summarizes

Run:
  uv run python 01_langchain_basics/05_tools_basics.py
"""
from langchain_core.messages import HumanMessage, ToolMessage
from langchain.tools import tool

from _llm import get_llm

# The @tool decorator turns a function into something the LLM can "see".
# Behind the scenes it:
#   - reads the docstring  -> becomes the tool's description (the model uses
#                              this to decide WHEN to call it)
#   - reads the type hints -> becomes the tool's input schema (JSON Schema)
#   - keeps the function callable from Python normally
@tool
def add(a: int, b: int) -> int:
    """Add two integers and return the sum."""
    return a + b


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city. Returns a short description."""
    # In a real app this would call an HTTP API. For learning, fake it.
    fake = {"paris": "Cloudy, 14°C", "tokyo": "Sunny, 22°C"}
    return fake.get(city.lower(), f"No weather data for {city}")


tools = [add, get_weather]

# bind_tools() returns a NEW model object that knows about these tools.
# It does NOT modify the original `llm`.
llm = get_llm()
llm_with_tools = llm.bind_tools(tools)

# When you call the model with tools bound, it can do one of two things:
#   (a) reply normally  — .content has text, .tool_calls is empty
#   (b) request a tool  — .content is empty, .tool_calls has the call(s)
messages = [HumanMessage(content="What's 17 plus 25, and what's the weather in Tokyo?")]
ai_msg = llm_with_tools.invoke(messages)

print("--- Model's first response ---")
print(f"Content: {ai_msg.content!r}")
print(f"Tool calls: {ai_msg.tool_calls}")
print()

# Append the AI message AND the tool results, then re-invoke for the final answer.
# This loop ("call tools, append results, re-ask the model") is exactly what an
# agent does. In Lesson 2.5 we'll let LangGraph handle this loop for us.
messages.append(ai_msg)

tools_by_name = {t.name: t for t in tools}
for call in ai_msg.tool_calls:
    tool_obj = tools_by_name[call["name"]]
    result = tool_obj.invoke(call["args"])
    print(f"Ran tool `{call['name']}` with {call['args']} -> {result}")
    messages.append(
        ToolMessage(content=str(result), tool_call_id=call["id"])
    )

print()
final = llm_with_tools.invoke(messages)
print("--- Final answer ---")
print(final.content)

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Add a third tool `multiply(a, b)` and ask a question that uses it.
#   2. Ask a question that uses NO tools (e.g., "tell me a joke") and observe
#      that .tool_calls is empty and .content has the joke.
# ─────────────────────────────────────────────

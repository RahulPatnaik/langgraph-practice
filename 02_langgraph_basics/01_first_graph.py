"""
Lesson 2.1 — Your first StateGraph.

What you'll learn:
  - The minimal LangGraph API: StateGraph, add_node, add_edge, compile, invoke
  - That a "graph" here is just a directed pipeline of Python functions
  - There's no LLM yet — we're learning the plumbing first

Run:
  uv run python 02_langgraph_basics/01_first_graph.py
"""
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END


# 1. Define the shape of state. This is the "whiteboard" that flows between nodes.
class State(TypedDict):
    text: str


# 2. Define nodes. A node is just a function: (state) -> partial update dict.
#    Whatever keys you return get merged into state (default reducer = replace).
def node_a(state: State) -> dict:
    return {"text": state["text"] + "A"}


def node_b(state: State) -> dict:
    return {"text": state["text"] + "B"}


# 3. Build the graph.
builder = StateGraph(State)
builder.add_node("node_a", node_a)
builder.add_node("node_b", node_b)

# 4. Wire it up. START and END are built-in sentinels.
builder.add_edge(START, "node_a")
builder.add_edge("node_a", "node_b")
builder.add_edge("node_b", END)

# 5. Compile it. Compiling validates the graph and gives you a runnable object.
graph = builder.compile()

# 6. Run it. The input dict must match the State shape.
result = graph.invoke({"text": ""})
print(result)
# Expected: {'text': 'AB'}

# Bonus: ASCII rendering of the graph (useful for debugging bigger ones).
print()
print("--- Graph structure ---")
print(graph.get_graph().draw_ascii())

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Add a third node `node_c` that appends "C" and wire it after node_b.
#   2. Start the graph from {"text": "start:"} and check the final string.
# ─────────────────────────────────────────────

"""
Lesson 2.3 — Conditional edges (branching).

What you'll learn:
  - How to choose the next node based on state
  - The "router function" pattern: it returns the NAME of the next node
  - This is how agents decide between "call a tool" and "finish"

Run:
  uv run python 02_langgraph_basics/03_conditional_edges.py
"""
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    number: int
    label: str


def classify(state: State) -> dict:
    # This node doesn't decide where to go — it just enriches state.
    # The router runs AFTER and uses state to pick the next node.
    return {"label": "computed"}


def handle_even(state: State) -> dict:
    return {"label": f"{state['number']} is even"}


def handle_odd(state: State) -> dict:
    return {"label": f"{state['number']} is odd"}


# A router is a plain function: state -> str (the next node name).
def route(state: State) -> str:
    return "even" if state["number"] % 2 == 0 else "odd"


builder = StateGraph(State)
builder.add_node("classify", classify)
builder.add_node("even", handle_even)
builder.add_node("odd", handle_odd)

builder.add_edge(START, "classify")

# add_conditional_edges takes:
#   - the source node
#   - a router function (state -> string)
#   - a mapping from router-output -> target-node-name
builder.add_conditional_edges(
    "classify",
    route,
    {"even": "even", "odd": "odd"},
)

builder.add_edge("even", END)
builder.add_edge("odd", END)

graph = builder.compile()

print(graph.invoke({"number": 4, "label": ""}))
print(graph.invoke({"number": 7, "label": ""}))

# This pattern — node decides, router branches — is exactly how the ReAct
# agent loop in Lesson 5 works:
#   model_node → router(should_call_tool?) → [tool_node | END]
#                                              ↑________|
#                                           tool_node loops back to model_node

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Add a third branch for "zero" (number == 0 -> handle_zero -> END).
#   2. Make the router return END directly when number > 100 (you can use END
#      as a target string in the mapping).
# ─────────────────────────────────────────────

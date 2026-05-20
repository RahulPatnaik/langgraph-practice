"""
Lesson 2.2 — State, TypedDict, and reducers.

What you'll learn:
  - The default reducer REPLACES values. That's surprising for lists.
  - How `Annotated[..., reducer_fn]` changes the merge behavior.
  - Why `add_messages` (next lesson) is just a reducer for message lists.

Run:
  uv run python 02_langgraph_basics/02_state_typed_dict.py
"""
import operator
from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END


# Two state shapes side-by-side. The ONLY difference is the reducer on `items`.

class StateReplace(TypedDict):
    # No annotation -> default reducer -> NEW VALUE REPLACES OLD VALUE.
    items: list[str]


class StateAppend(TypedDict):
    # `operator.add` for lists = list concatenation.
    # So each node's update gets *appended*, not replaced.
    items: Annotated[list[str], operator.add]


def add_one(state) -> dict:
    return {"items": ["one"]}


def add_two(state) -> dict:
    return {"items": ["two"]}


def build(StateType):
    g = StateGraph(StateType)
    g.add_node("a", add_one)
    g.add_node("b", add_two)
    g.add_edge(START, "a")
    g.add_edge("a", "b")
    g.add_edge("b", END)
    return g.compile()


print("--- StateReplace (default reducer) ---")
print(build(StateReplace).invoke({"items": []}))
# {'items': ['two']}   ← node_b's return REPLACED node_a's return.

print()
print("--- StateAppend (operator.add reducer) ---")
print(build(StateAppend).invoke({"items": []}))
# {'items': ['one', 'two']}   ← both got appended.

# Mental model:
#   The reducer is a 2-arg function: (current_value, update) -> new_value.
#   Default reducer is basically `lambda old, new: new`.
#   `operator.add` is `lambda old, new: old + new`.
#   You can write your own — e.g., to deduplicate, or to keep a max, etc.

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Write a custom reducer that keeps only the last 3 items in the list
#      (a "rolling window"). Use it instead of operator.add.
#   2. Add a `count: Annotated[int, operator.add]` field — now `count` will sum
#      across nodes that return {"count": 1}.
# ─────────────────────────────────────────────

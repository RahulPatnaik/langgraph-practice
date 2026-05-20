# 02 — LangGraph Basics

## Why does LangGraph exist?

LangChain gives you the pieces (model, prompt, tool). But once you start chaining real LLM calls together you hit problems:
- "After step A, *sometimes* go to B, sometimes to C — depends on what the model said."
- "If the tool call fails, retry once, then give up."
- "Keep track of the conversation history across many turns."
- "Resume this conversation tomorrow exactly where it left off."

You can solve these with `if`/`else` and a big global dict. But that becomes spaghetti fast.

**LangGraph models your application as a graph.** Nodes are functions. Edges are transitions between them. State is a typed dict that flows through the graph. The runtime handles persistence, retries, branching, streaming, and visualization for you.

If you've ever drawn a flowchart on a whiteboard for an LLM workflow — LangGraph lets you write that flowchart as code.

## Core vocabulary

| Term | Meaning |
|------|---------|
| **StateGraph** | The graph builder. You add nodes and edges to it, then `.compile()` it. |
| **State** | A `TypedDict` describing the data that flows through the graph. Each node reads it and returns a partial update. |
| **Node** | A Python function that takes state and returns a dict of updates. |
| **Edge** | A connection from one node to another. Can be unconditional or conditional. |
| **Reducer** | A function (via `Annotated[..., reducer]`) that says *how* to merge updates into state. Default = replace. `add_messages` = append. |
| **Checkpointer** | Persists state to a store (memory, sqlite, postgres). Enables "resume where I left off". |
| **`START` / `END`** | Built-in sentinel nodes for entry and exit. |

## The lessons in this folder

1. **`01_first_graph.py`** — A 2-node graph that just appends strings. No LLM yet. Get comfortable with the API.
2. **`02_state_typed_dict.py`** — What `Annotated` and reducers actually do. The "replace vs. append" mental model.
3. **`03_conditional_edges.py`** — Branching: choose the next node based on state.
4. **`04_chatbot_with_memory.py`** — A real chatbot using `MessagesState` + `add_messages`.
5. **`05_tool_calling_agent.py`** — A ReAct-style agent: LLM ↔ tools loop, built with `create_react_agent`.
6. **`06_checkpointing.py`** — Pausing and resuming conversations with `thread_id`.

## How to think about state

Imagine state as a **shared whiteboard**. Each node walks up, reads what's on it, and writes a small update. The reducer decides whether new writes *replace* the old value or *merge* with it (e.g., appending to a list).

That's it. Most LangGraph confusion goes away once that clicks.

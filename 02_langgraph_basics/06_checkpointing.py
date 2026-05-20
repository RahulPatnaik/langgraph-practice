"""
Lesson 2.6 — Checkpointing: persistent conversation memory.

What you'll learn:
  - A "checkpointer" saves graph state after every node, keyed by thread_id
  - You pass a thread_id at .invoke() time; state is auto-loaded and auto-saved
  - This is how production chatbots remember you across requests / restarts

Run:
  uv run python 02_langgraph_basics/06_checkpointing.py
"""
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END, MessagesState

from _llm import get_llm

llm = get_llm()


def chatbot(state: MessagesState) -> dict:
    return {"messages": [llm.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("chatbot", chatbot)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

# MemorySaver = in-process dict. Fine for demos / single-process apps.
# In production you'd use SqliteSaver or PostgresSaver (same interface).
checkpointer = MemorySaver()

graph = builder.compile(checkpointer=checkpointer)

# The MAGIC: we pass a `thread_id` in config. The checkpointer:
#   - on .invoke(): loads any prior state for this thread, applies the input,
#                    runs the graph, then SAVES the new state for next time.
#   - on next call: continues from where it left off.
config = {"configurable": {"thread_id": "user-rahul-session-1"}}

graph.invoke({"messages": [{"role": "user", "content": "Hi, I'm Rahul. I love mangoes."}]}, config=config)
graph.invoke({"messages": [{"role": "user", "content": "What did I say I love?"}]}, config=config)

# Read the saved state directly — this is what's on the "whiteboard" now.
state = graph.get_state(config)
print("--- Full saved conversation for thread 'user-rahul-session-1' ---")
for msg in state.values["messages"]:
    print(f"[{msg.type}] {msg.content}")

# --- Switch to a DIFFERENT thread_id — fresh memory ---
print()
print("--- Same graph, different thread_id — should NOT remember Rahul ---")
config2 = {"configurable": {"thread_id": "someone-else"}}
result = graph.invoke({"messages": [{"role": "user", "content": "Do you know my name?"}]}, config=config2)
print(result["messages"][-1].content)

# Why this matters:
#   - In a FastAPI backend, you'd use the user's session ID as thread_id.
#   - Restart the server? State is still in the checkpointer (if persistent).
#   - Want time-travel debugging? get_state_history() returns every checkpoint.

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Swap MemorySaver for SqliteSaver:
#        from langgraph.checkpoint.sqlite import SqliteSaver
#        with SqliteSaver.from_conn_string("checkpoints.db") as checkpointer:
#            graph = builder.compile(checkpointer=checkpointer)
#      Now run the script twice — the second run will remember the first.
#   2. Call graph.get_state_history(config) and print how many checkpoints exist
#      for the thread.
# ─────────────────────────────────────────────

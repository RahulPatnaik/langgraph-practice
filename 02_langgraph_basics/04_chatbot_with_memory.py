"""
Lesson 2.4 — A real chatbot with conversation memory.

What you'll learn:
  - `MessagesState` — a prebuilt TypedDict with `messages: Annotated[list, add_messages]`
  - How `add_messages` reducer handles appending, dedup-by-id, and message-list merging
  - A single-node graph IS a valid graph (LangGraph is overkill here, but the
    pattern scales to many nodes)

Run:
  uv run python 02_langgraph_basics/04_chatbot_with_memory.py
"""
from langgraph.graph import StateGraph, START, END, MessagesState

from _llm import get_llm

llm = get_llm()


# A chatbot node: take all messages so far, ask the LLM, return its reply.
# Returning {"messages": [ai_msg]} triggers the add_messages reducer to APPEND.
def chatbot(state: MessagesState) -> dict:
    ai_msg = llm.invoke(state["messages"])
    return {"messages": [ai_msg]}


builder = StateGraph(MessagesState)
builder.add_node("chatbot", chatbot)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

graph = builder.compile()

# --- Run a single turn ---
result = graph.invoke({"messages": [{"role": "user", "content": "Hi! My name is Rahul."}]})
print("--- Turn 1 ---")
print(result["messages"][-1].content)
print()

# --- Run multi-turn manually ---
# We thread the *previous* state's messages back in. The reducer appends the new
# human message, the chatbot node appends its reply, and so on.
conversation = result  # carry forward
conversation = graph.invoke(
    {"messages": conversation["messages"] + [{"role": "user", "content": "What's my name?"}]}
)
print("--- Turn 2 (should remember the name) ---")
print(conversation["messages"][-1].content)

# This is fine for a script, but it's awkward to pass the message list around
# every turn. The fix: a *checkpointer* (Lesson 6) — then you just pass a
# thread_id and LangGraph remembers the messages for you.

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Add a system message at the start to give the bot a persona.
#   2. Loop the script as an interactive REPL: while True, input(), send, print.
#      (Stop with Ctrl+C.)
# ─────────────────────────────────────────────

"""
Lesson 1.2 — Messages and roles.

What you'll learn:
  - Why chat APIs use *roles* (system, human, ai) instead of one big string
  - How to construct a multi-turn conversation manually
  - What each message type is for

Run:
  uv run python 01_langchain_basics/02_messages_and_roles.py
"""
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from _llm import get_llm

llm = get_llm()

# A conversation is a *list* of messages, in order, oldest first.
#
# - SystemMessage: instructions/persona for the model. Sent once, at the top.
# - HumanMessage:  what the user said.
# - AIMessage:     what the model said previously (you include past replies
#                   so the model has context for the next turn).
messages = [
    SystemMessage(
        content="You are a terse pirate. Reply in pirate slang, max 2 sentences."
    ),
    HumanMessage(content="What's the weather like today?"),
    AIMessage(content="Arrr, can't be sayin', I be a language model with no eyes on the sky!"),
    HumanMessage(content="Fine. Tell me a joke about parrots instead."),
]

response = llm.invoke(messages)
print(response.content)

# Why does the AIMessage in the middle matter?
# Without it, the model wouldn't know it had already declined the weather question.
# Each turn provides *context* for the next reply. This is how "memory" works at
# the lowest level: you keep appending to the message list.

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Remove the SystemMessage and re-run. Notice the pirate tone disappears.
#   2. Add another HumanMessage at the end and re-run — you're building a 5-turn
#      conversation by hand. (In Lesson 2.4 we'll let LangGraph manage this for us.)
# ─────────────────────────────────────────────

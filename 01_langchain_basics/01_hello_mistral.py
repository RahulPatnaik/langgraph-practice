"""
Lesson 1.1 — Hello, Mistral.

What you'll learn:
  - How to instantiate a chat model
  - How to send a single message and get a reply
  - What a `response` object actually contains

Run:
  uv run python 01_langchain_basics/01_hello_mistral.py
"""
from _llm import get_llm

# Build the model. Under the hood this is just a configured client.
# Nothing has been sent to Mistral yet — the network call happens on .invoke().
llm = get_llm()

# .invoke() takes a string OR a list of messages and returns an AIMessage.
# When you pass a plain string, LangChain wraps it as a HumanMessage automatically.
response = llm.invoke("In one sentence, what is LangChain?")

# `response` is an AIMessage object, not a string.
# - .content is the text
# - .response_metadata has token usage, model name, etc.
# - .id is unique per call
print("--- Reply text ---")
print(response.content)
print()
print("--- Metadata ---")
print(response.response_metadata)

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Ask the model a different question and print the reply.
#   2. Change `temperature=0.2` in _llm.py to `temperature=1.0` and run twice.
#      Notice how the answer becomes more varied.
#      (Hint: temperature controls randomness — 0 is deterministic, 1+ is creative.)
# ─────────────────────────────────────────────

"""
Lesson 1.3 — Prompt templates.

What you'll learn:
  - Why f-strings are NOT the right way to build prompts
  - How ChatPromptTemplate makes prompts reusable and parameterized
  - How to mix system + human messages in a template

Run:
  uv run python 01_langchain_basics/03_prompt_templates.py
"""
from langchain_core.prompts import ChatPromptTemplate

from _llm import get_llm

llm = get_llm()

# A ChatPromptTemplate is a *recipe* for a list of messages.
# Variables like {topic} are placeholders that get filled in at call time.
#
# Why not just use Python f-strings?
#   1. Templates are reusable — same shape, different inputs.
#   2. They keep system + human structure intact (you don't lose the role info).
#   3. They compose with other LangChain components via the | operator (Lesson 4).
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful tutor who explains things with analogies."),
        ("human", "Explain {topic} to me like I'm {age} years old."),
    ]
)

# .invoke() fills in the variables and returns a "PromptValue" (basically the
# message list). You normally pipe this straight into the model — but here we'll
# do it in two steps so you can see the intermediate result.
filled = prompt.invoke({"topic": "recursion", "age": 10})
print("--- Filled prompt (what the model will see) ---")
for msg in filled.to_messages():
    print(f"[{msg.type}] {msg.content}")
print()

# Now send the filled prompt to the model:
response = llm.invoke(filled)
print("--- Model reply ---")
print(response.content)

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Change the variables to {"topic": "TCP handshakes", "age": 25} and rerun.
#   2. Add a third variable {style} to the human message and pass "in haiku".
# ─────────────────────────────────────────────

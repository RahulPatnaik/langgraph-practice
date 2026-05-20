"""
Lesson 1.4 — Chains with LCEL (LangChain Expression Language).

What you'll learn:
  - The `|` pipe operator: how it composes components into a pipeline
  - How `prompt | model | parser` becomes one callable
  - Why this is more than just syntactic sugar (it gives you streaming, batching,
    and async for free)

Run:
  uv run python 01_langchain_basics/04_chains_lcel.py
"""
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from _llm import get_llm

llm = get_llm()

# Components:
#   1. prompt  — turns a dict of inputs into a message list
#   2. llm     — turns a message list into an AIMessage
#   3. parser  — turns an AIMessage into a plain string (.content extraction)
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You write short, snappy product taglines."),
        ("human", "Write 3 taglines for a product called {product}."),
    ]
)
parser = StrOutputParser()

# The `|` pipe operator composes them. Think of it like Unix pipes:
#   echo "hello" | grep h | wc -l
# In LangChain:
#   {"product": "..."}  →  prompt  →  messages  →  llm  →  AIMessage  →  parser  →  str
chain = prompt | llm | parser

# Now `chain` behaves like a single function:
result = chain.invoke({"product": "an umbrella that predicts rain"})
print("--- Result ---")
print(result)
print()

# Bonus: because it's a chain, you get .stream() and .batch() for free.
print("--- Streaming the same chain (chunks as they arrive) ---")
for chunk in chain.stream({"product": "socks with built-in GPS"}):
    print(chunk, end="", flush=True)
print()

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Remove the parser from the chain. What type does .invoke() return now?
#   2. Use .batch([...]) to send 3 different products in parallel — it's faster
#      than calling .invoke() 3 times because LangChain runs them concurrently.
# ─────────────────────────────────────────────

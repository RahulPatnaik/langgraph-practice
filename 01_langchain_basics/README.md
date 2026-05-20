# 01 — LangChain Basics

## Why does LangChain exist?

If you only ever talked to one LLM provider, you wouldn't need LangChain. You'd just hit their HTTP API.

But the moment you want to:
- Swap models without rewriting your app
- Compose prompts + LLM calls + tools into reusable pipelines
- Give your model the ability to call functions (tools)
- Reuse the same code for OpenAI, Anthropic, Mistral, Gemini, etc.

...you want a thin abstraction layer. **That's LangChain.**

LangChain **1.x** (released in 2025) cleaned up years of API churn. The pieces are now:
- `langchain-core` — the abstract types (`BaseMessage`, `BaseChatModel`, `Runnable`)
- `langchain` — high-level helpers (`init_chat_model`, `create_agent`)
- `langchain-<provider>` — one package per LLM provider (e.g., `langchain-mistralai`)

## Core vocabulary

| Term | Meaning |
|------|---------|
| **Chat model** | An object that takes a list of messages and returns a message. Provider-agnostic interface. |
| **Message** | A turn in a conversation: `SystemMessage`, `HumanMessage`, `AIMessage`, `ToolMessage`. |
| **Prompt template** | A reusable, parameterized prompt. Slots like `{topic}` get filled in at runtime. |
| **Chain** | A pipeline of components, composed with the `|` (pipe) operator. Input flows left-to-right. |
| **Tool** | A Python function the LLM can decide to call. The `@tool` decorator wraps it up with a name + schema. |

## The lessons in this folder

Work through them in order:

1. **`01_hello_mistral.py`** — Your first LLM call. Loads the API key, sends a message, prints the reply.
2. **`02_messages_and_roles.py`** — System vs. human vs. AI messages. Why roles matter.
3. **`03_prompt_templates.py`** — Parameterized prompts. The right way to "string-format" a prompt.
4. **`04_chains_lcel.py`** — The `|` pipe operator. `prompt | model | parser` style.
5. **`05_tools_basics.py`** — Defining tools and letting the model call them.

## How to run

From the project root:
```bash
uv run python 01_langchain_basics/01_hello_mistral.py
```

Each script is self-contained and prints meaningful output. Read the source, run it, then read the source again.

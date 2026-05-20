# 03 — FastMCP (Model Context Protocol)

## Why does MCP exist?

In Lesson 1.5 you defined a tool *inside your Python script* and bound it to your model. That works when your tool is a Python function in the same process.

But what if:
- The tool is a database your DevOps team manages?
- The tool is a file system on a remote machine?
- You want Claude Desktop, Cursor, AND your custom agent to all use the same tool — without re-implementing it three times?

**MCP (Model Context Protocol)** is an open protocol Anthropic published in late 2024 that solves this. Think of it as **"USB-C for LLM tools"**: any MCP-compatible client can talk to any MCP-compatible server.

An MCP server exposes three things over a standardized wire protocol:
- **Tools** — functions the LLM can call (same idea as `@tool`)
- **Resources** — read-only data (think: files, database rows, config)
- **Prompts** — pre-baked prompt templates the user can invoke

**FastMCP** is the Python framework that makes building MCP servers easy. v2/v3 is the actively maintained one and the recommended way to do this in Python now (it's the upstream that the official MCP Python SDK incorporates).

## Core vocabulary

| Term | Meaning |
|------|---------|
| **MCP server** | A process that exposes tools/resources/prompts over MCP. Stays running. |
| **MCP client** | A process (Claude Desktop, your agent, etc.) that connects to a server. |
| **Transport** | How they talk: `stdio` (subprocess), `http` (network), `in-memory` (same process, for tests). |
| **Tool** | A function on the server. The client calls it by name with JSON args. |
| **Resource** | A read-only chunk of data on the server, addressed by a URI like `info://version`. |
| **Prompt** | A named, parameterized prompt the server can hand to a client. |

## The lessons in this folder

1. **`01_hello_server.py`** — A FastMCP server with one tool. Standalone — you can run it and stop it.
2. **`02_resources_and_prompts.py`** — Beyond tools: add a resource and a prompt to the same server.
3. **`03_client_using_server.py`** — Connect to the server from a LangGraph agent (in-memory transport — no subprocess needed for the demo).

## How to think about MCP

It's just RPC (remote procedure call) with a schema. The server says *"here are the functions I expose, here are their argument types"*. The client says *"call function X with these args"*. The wire format is JSON-RPC over a transport of your choice.

The reason it's a Big Deal is that everyone agrees on the schema, so tools become *portable* across clients. That's the whole point.

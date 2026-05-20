# 04 — A2A (Agent-to-Agent) Protocol — Intro

## Why does A2A exist?

You've now seen three layers:

1. **LangChain** — your agent calls an LLM.
2. **LangGraph** — your agent has state, memory, and a controlled flow.
3. **MCP** — your agent can call out to *tools and data servers* over a standard wire format.

But what about agent-to-agent communication? What if your "Travel Planner" agent needs to ask a different team's "Hotels" agent for availability — over the network, possibly across companies?

You *could* expose the Hotels agent as an MCP server. But MCP is designed for the **tool-call** shape: synchronous request, simple JSON args, ideally short-lived. Agents talking to other agents have different needs:
- Long-running tasks (a research agent might think for 10 minutes)
- Streaming intermediate results back
- Multi-modal payloads (files, images)
- Authentication between organizations
- Discovery: "what can this agent actually do?"

**A2A (Agent-to-Agent protocol)** was published by Google in 2024 to standardize this. It's complementary to MCP — not a replacement.

Quick comparison:

|             | MCP                              | A2A                                                |
|-------------|----------------------------------|----------------------------------------------------|
| Use case    | LLM → tools/data                 | Agent → another agent                              |
| Shape       | Function-call style              | Task-based, async, streamable                      |
| Discovery   | List tools/resources             | "Agent Cards" — capability manifests at a known URL |
| Transport   | stdio / HTTP                     | HTTP (JSON-RPC + Server-Sent Events for streaming) |
| Maturity    | Widely adopted (Anthropic, etc.) | Newer, evolving                                     |

## Core vocabulary

| Term | Meaning |
|------|---------|
| **Agent** | A service that implements the A2A protocol. |
| **Agent Card** | A JSON manifest at `/.well-known/agent.json` describing what the agent can do. |
| **Task** | A unit of work the client agent sends to the server agent. Has a lifecycle (submitted → working → completed/failed). |
| **Message** | Content within a task — user turns, agent replies, files, etc. |
| **Streaming** | A2A supports SSE so the server can send intermediate updates while it's still working. |

## The lessons in this folder

This folder is intentionally lighter than the others — A2A is newer, your team may use a specific implementation, and the basics are best learned by reading the spec + watching one round-trip happen.

1. **`01_concepts.md`** — A deeper conceptual walkthrough. Read this first.
2. **`02_minimal_a2a_demo.py`** — A tiny demo of two LangGraph agents talking to each other in the A2A *shape* (not the full SDK — we mock the wire protocol so you can see the message flow).

## What to read next (when you're ready)

- **Official spec & docs:** https://a2a-protocol.org/
- **Python SDK:** `pip install a2a-sdk` — production-grade, but heavier
- **LangGraph + A2A:** the langgraph docs have integration examples once you're comfortable

# LangGraph Practice — Internship Prep Curriculum

A hands-on, beginner-friendly tour of the four libraries your team uses:

1. **LangChain 1.x** — the foundation: chat models, prompts, tools, chains
2. **LangGraph** — the orchestration layer: stateful graphs of LLM calls
3. **FastMCP** — the Model Context Protocol: how agents talk to tools/data servers
4. **A2A (Agent-to-Agent)** — how agents talk to other agents

Each folder builds on the previous one. Each script is small, runs on its own, and ends with a small `# TRY THIS:` exercise so you actually internalize the idea.

---

## Setup (do this once)

### 1. Install `uv` if you don't have it
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# or: pipx install uv
```

`uv` is a fast Python package manager. Three commands matter:
- `uv sync` — install everything in `pyproject.toml` into a local `.venv/`
- `uv run python <file>` — run a script with that venv active (no activation needed)
- `uv add <pkg>` — add a new dependency

### 2. Install the project deps
From this folder:
```bash
uv sync
```
This creates `.venv/` and installs LangChain, LangGraph, FastMCP, etc.

### 3. Check your `.env`
Your `.env` should contain:
```
MISTRAL_API_KEY=...your-key...
```
(One already exists in this folder. If you don't have a key, get one free at https://console.mistral.ai/.)

### 4. Run your first script
```bash
uv run python 01_langchain_basics/01_hello_mistral.py
```
You should see a Mistral response printed to your terminal.

---

## The Curriculum

Work through these **in order**. Each folder has its own `README.md` that explains the concepts before you dive into code.

| # | Folder | What you'll learn |
|---|--------|--------------------|
| 1 | [`01_langchain_basics/`](./01_langchain_basics/) | Talking to LLMs, messages, prompts, chains, tool calling |
| 2 | [`02_langgraph_basics/`](./02_langgraph_basics/) | Stateful graphs: nodes, edges, state, memory, ReAct agents |
| 3 | [`03_fastmcp/`](./03_fastmcp/) | Building MCP servers and connecting them to agents |
| 4 | [`04_a2a_intro/`](./04_a2a_intro/) | How agents communicate with other agents (concepts + tiny demo) |

**Budget:** ~2-4 hours per folder if you're new to this. Don't rush — actually do the `TRY THIS` exercises.

---

## Mental model: how these pieces fit together

```
        ┌─────────────────────────────────────────────┐
        │  Your application (e.g., FastAPI backend)   │
        └────────────────────┬────────────────────────┘
                             │
                ┌────────────▼────────────┐
                │  LangGraph              │  ← orchestrates the *flow*
                │  (state machine of      │     ("when X happens, go to Y")
                │   LLM/tool calls)       │
                └─┬──────────────┬────────┘
                  │              │
        ┌─────────▼────┐   ┌─────▼────────┐
        │  LangChain   │   │   FastMCP    │  ← exposes tools/data to LLMs
        │  (LLM, tools,│   │   servers    │     in a standard wire format
        │   prompts)   │   │              │
        └──────────────┘   └──────────────┘

                       A2A: how *this whole stack* talks
                       to *another* agent stack over HTTP
```

Roughly:
- **LangChain** gives you the building blocks (a chat model, a prompt, a tool).
- **LangGraph** lets you arrange those blocks into a controllable flow with memory.
- **FastMCP** is how you wrap tools/data so any MCP-aware client (Claude Desktop, your agent, etc.) can use them.
- **A2A** is the protocol for one agent service to call another over the network.

---

## Tips for learning

1. **Type the code, don't copy-paste.** Muscle memory matters more than you think.
2. **Run every script.** Read the printed output, then re-read the source.
3. **Do the `TRY THIS` exercises.** They're small on purpose.
4. **When you get an error, read it twice before Googling.** Most errors here will be missing env vars or wrong package versions.
5. **Ask "why" not "what".** The .md files explain *why* each piece exists — that's the part you need to remember.

Good luck — by the end you'll have built a chatbot, a tool-using agent, an MCP server, and a tiny multi-agent system. Let's go.

# A2A Concepts

A more thorough walk-through before the code demo.

## The big picture

You have two agents:
- **Client agent** — initiates the conversation. Could be your LangGraph app.
- **Server agent** — receives the task and does work. Also could be a LangGraph app, or anything else that speaks A2A.

A2A defines:
1. **How they discover each other's capabilities** (Agent Cards)
2. **How they exchange tasks and messages** (JSON-RPC over HTTP)
3. **How streaming updates flow** (Server-Sent Events)
4. **How they authenticate** (standard HTTP auth: API keys, OAuth, mTLS)

## 1. Agent Cards — the capability manifest

Every A2A-compatible agent exposes an Agent Card at a well-known URL:

```
GET https://hotels-agent.example.com/.well-known/agent.json
```

It returns something like:
```json
{
  "name": "Hotels Agent",
  "description": "Searches and books hotels worldwide",
  "url": "https://hotels-agent.example.com/a2a",
  "version": "1.0.0",
  "capabilities": {
    "streaming": true,
    "pushNotifications": false
  },
  "skills": [
    {
      "id": "search_hotels",
      "name": "Search Hotels",
      "description": "Find hotels matching criteria",
      "inputModes": ["text"],
      "outputModes": ["text", "data"]
    }
  ]
}
```

The Agent Card is to A2A what `package.json` is to npm — it tells you *what this thing is and what it can do* before you talk to it.

## 2. Tasks — the unit of work

When the client agent wants the server to do something, it creates a **task**:

```http
POST https://hotels-agent.example.com/a2a
Content-Type: application/json

{
  "jsonrpc": "2.0",
  "method": "tasks/send",
  "params": {
    "id": "task-abc-123",
    "message": {
      "role": "user",
      "parts": [
        {"type": "text", "text": "Find me a hotel in Paris under €200/night"}
      ]
    }
  },
  "id": 1
}
```

The server responds with the initial task state:
```json
{
  "id": "task-abc-123",
  "status": {"state": "working"},
  "history": [...]
}
```

Task states: `submitted → working → input-required → completed / failed / canceled`.

The `input-required` state is interesting — it's how the server agent says "I need more info from you before I can continue." (Think: a human approving a booking.)

## 3. Streaming — `tasks/sendSubscribe`

For long-running tasks, the client uses `tasks/sendSubscribe` instead of `tasks/send`. The server keeps an HTTP connection open and pushes Server-Sent Events as the task progresses:

```
event: status
data: {"taskId": "task-abc-123", "state": "working", "message": "Searching..."}

event: artifact
data: {"taskId": "task-abc-123", "artifact": {...partial result...}}

event: status
data: {"taskId": "task-abc-123", "state": "completed"}
```

This is how a research agent can show you its progress instead of going silent for 5 minutes.

## 4. Messages and parts

A message is made up of one or more **parts**. Each part has a type:
- `text` — plain text
- `file` — a file reference (URI or base64)
- `data` — structured JSON

This is how A2A supports multi-modal content. Your client agent can send a PDF + a question, and the server agent can stream back text + a chart image.

## Where A2A fits with everything else

```
┌──────────────────────────────────────────────────────────────┐
│  Your LangGraph app (the "Travel Planner" client agent)       │
│                                                                │
│   - LangChain for model + prompts                              │
│   - LangGraph for state + flow                                 │
│   - MCP servers for tools (a flight-search MCP server, etc.)   │
│                                                                │
└──────────────┬──────────────────────────────────────┬──────────┘
               │                                       │
        A2A over HTTP                          A2A over HTTP
               ▼                                       ▼
┌─────────────────────────┐              ┌─────────────────────────┐
│  Hotels Agent (theirs)  │              │  Visa Agent (theirs)    │
│  Probably also LangGraph│              │  Could be any framework │
└─────────────────────────┘              └─────────────────────────┘
```

**The key insight:** A2A is the *outermost* layer. Inside each agent, you can still use LangGraph + LangChain + MCP. A2A just standardizes the API *between* agents.

## Why your internship is using all four

If your team is building any kind of multi-agent system that crosses team or service boundaries, you'd typically:
1. Build each agent internally with **LangGraph + LangChain**.
2. Let each agent use **MCP** to talk to backend tools and data.
3. Expose each agent via **A2A** so other agents (yours or third-party) can use them.
4. Wrap the whole thing in a **FastAPI** service for the entry point.

That's the architecture. You don't have to memorize it — but recognizing the layers when you see them will save you a lot of confusion in your first weeks.

"""
Lesson 4.2 — A minimal A2A demo (mocked wire protocol).

What you'll learn:
  - The *shape* of an A2A interaction: Agent Card discovery → task send → task complete
  - That a "server agent" can itself be a LangGraph agent under the hood
  - Where in your code each layer (A2A, LangGraph, LangChain) lives

What this is NOT:
  - A full A2A SDK implementation. We mock the wire format with plain dicts so
    you see the protocol shape without having to install the full `a2a-sdk`.
  - For real apps, install `a2a-sdk` and use its server/client classes.

Run:
  uv run python 04_a2a_intro/02_minimal_a2a_demo.py
"""
import sys
import uuid
from pathlib import Path

from langchain.agents import create_agent
from langchain.tools import tool

# Reuse the Mistral helper from folder 2.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "02_langgraph_basics"))
from _llm import get_llm  # noqa: E402


# ─────────────────────────────────────────────────────────────────
# THE SERVER AGENT — a real LangGraph agent that we'll wrap in an A2A facade
# ─────────────────────────────────────────────────────────────────

@tool
def search_hotels(city: str, max_price: int) -> str:
    """Find hotels in a city under a max nightly price (EUR)."""
    fake = [
        ("Paris", "Hotel Bonjour", 150),
        ("Paris", "Le Petit Inn", 95),
        ("Paris", "Grand Plaza", 380),
        ("Tokyo", "Sakura Hostel", 60),
    ]
    matches = [(name, price) for c, name, price in fake if c.lower() == city.lower() and price <= max_price]
    if not matches:
        return f"No hotels in {city} under €{max_price}."
    return "; ".join(f"{n} (€{p})" for n, p in matches)


_server_agent = create_agent(get_llm(), tools=[search_hotels])


def server_agent_card() -> dict:
    """The Agent Card — capability manifest. In real life served at /.well-known/agent.json."""
    return {
        "name": "Hotels Agent",
        "description": "Finds hotels using a fake catalog. Demo agent.",
        "url": "http://localhost:8000/a2a",   # pretend
        "version": "0.1.0",
        "capabilities": {"streaming": False},
        "skills": [
            {
                "id": "find_hotels",
                "name": "Find hotels by city and budget",
                "inputModes": ["text"],
                "outputModes": ["text"],
            }
        ],
    }


def server_handle_task(task: dict) -> dict:
    """Mock of the A2A `tasks/send` handler.

    Real implementation would be an HTTP POST handler. Here it's a function.
    """
    user_text = task["message"]["parts"][0]["text"]
    print(f"  [Server] received task {task['id']!r}: {user_text!r}")

    # Hand the user's text to our internal LangGraph agent.
    result = _server_agent.invoke({"messages": [{"role": "user", "content": user_text}]})
    final = result["messages"][-1].content

    # Return the task in completed state with the agent's reply as a message.
    return {
        "id": task["id"],
        "status": {"state": "completed"},
        "history": task["message"],
        "result": {
            "role": "agent",
            "parts": [{"type": "text", "text": final}],
        },
    }


# ─────────────────────────────────────────────────────────────────
# THE CLIENT AGENT — wants to find a hotel; calls the server over "A2A"
# ─────────────────────────────────────────────────────────────────

def client_discover(server_url: str) -> dict:
    """Mock of GET /.well-known/agent.json."""
    print(f"[Client] GET {server_url}/.well-known/agent.json")
    return server_agent_card()


def client_send_task(server_url: str, user_text: str) -> dict:
    """Mock of POST /a2a tasks/send."""
    task = {
        "id": str(uuid.uuid4()),
        "message": {
            "role": "user",
            "parts": [{"type": "text", "text": user_text}],
        },
    }
    print(f"[Client] POST {server_url}/a2a with task {task['id']!r}")
    return server_handle_task(task)


# ─────────────────────────────────────────────────────────────────
# THE DEMO
# ─────────────────────────────────────────────────────────────────

def main():
    server_url = "http://hotels-agent.example.com"

    # Step 1: Discover what the server can do.
    card = client_discover(server_url)
    print(f"[Client] discovered agent: {card['name']} — skills: {[s['id'] for s in card['skills']]}")
    print()

    # Step 2: Send a task.
    result = client_send_task(server_url, "Find a hotel in Paris under 200 EUR/night")
    print()

    # Step 3: Read the result.
    print("[Client] task complete. Final state:", result["status"]["state"])
    print("[Client] agent replied:")
    print("  ", result["result"]["parts"][0]["text"])


if __name__ == "__main__":
    main()


# ─────────────────────────────────────────────
# TRY THIS:
#   1. Add a second skill to the Agent Card (e.g., "book_hotel") and a matching
#      tool on the server. Send a task that exercises both.
#   2. Install `a2a-sdk` (`uv add a2a-sdk`) and rewrite this demo using the real
#      SDK — the client/server classes will replace our mock functions.
#   3. Imagine adding a THIRD agent ("Visa Agent"). How would the client agent
#      coordinate calling both? (Hint: it's just two A2A calls + your own
#      LangGraph state holding the partial results.)
# ─────────────────────────────────────────────

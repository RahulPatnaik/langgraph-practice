"""
Lesson 3.2 — Resources and prompts on the server.

What you'll learn:
  - @mcp.resource — expose read-only data via a URI
  - @mcp.prompt — expose a reusable prompt template
  - The three primitives (tool/resource/prompt) cover most of what an LLM
    integration needs

Run:
  uv run python 03_fastmcp/02_resources_and_prompts.py
(Same as before — it just sits there. Lesson 3.3 will actually call into it.)
"""
import json
from datetime import datetime

from fastmcp import FastMCP

mcp = FastMCP("knowledge-server")


# --- A tool: an *action* the LLM can take ---
@mcp.tool
def search_notes(query: str) -> list[str]:
    """Search the user's notes for a query string."""
    fake_notes = [
        "Meeting with Priya on Monday",
        "Buy mangoes",
        "LangGraph internship starts next week",
    ]
    return [n for n in fake_notes if query.lower() in n.lower()]


# --- A resource: read-only data addressed by URI ---
# URIs can have any scheme. By convention: scheme tells you what kind of thing it is.
@mcp.resource("info://server-version")
def server_version() -> str:
    """Returns the server version as JSON."""
    return json.dumps({"name": "knowledge-server", "version": "0.1.0"})


@mcp.resource("info://current-time")
def current_time() -> str:
    """Returns the current server time."""
    return datetime.now().isoformat()


# Resources can be PARAMETERIZED too — the URI template uses {var} like Flask routes.
@mcp.resource("user://{user_id}/profile")
def user_profile(user_id: str) -> str:
    """Fetch a fake user profile by ID."""
    return json.dumps({"user_id": user_id, "name": f"User-{user_id}", "tier": "free"})


# --- A prompt: a reusable, parameterized prompt template ---
# Clients can list these and offer them to the user as "slash commands" etc.
@mcp.prompt
def summarize(text: str, style: str = "bullet points") -> str:
    """Summarize text in a given style."""
    return f"Summarize the following text in {style}:\n\n{text}"


if __name__ == "__main__":
    mcp.run()

# ─────────────────────────────────────────────
# TRY THIS:
#   1. Add a resource `config://settings` returning JSON of any 2 config values.
#   2. Add a prompt `code_review(language, code)` that asks for a review.
# ─────────────────────────────────────────────

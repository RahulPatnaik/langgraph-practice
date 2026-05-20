"""
Shared helper: build a ChatMistralAI model from the .env key.

Why a helper? Every script needs the same setup. DRY it up here so
each lesson stays focused on the *new* concept it's teaching.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI

# Load .env from the project root (two folders up from this file is one too many;
# .env sits next to pyproject.toml at the repo root).
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_PROJECT_ROOT / ".env")


def get_llm(model: str = "open-mistral-7b", temperature: float = 0.2):
    """
    Returns a ChatMistralAI instance.

    - `open-mistral-7b` is small, cheap, and reliably available on the free
      tier. If you want stronger answers, try `mistral-small-latest` or
      `mistral-large-latest` — but those sometimes return 429s under load.
    - `temperature=0.2` keeps answers mostly deterministic so the examples
      print similar output each run.
    """
    # langchain-mistralai expects MISTRAL_API_KEY (or you can pass api_key=...).
    api_key = os.getenv("MISTRAL_API_KEY") or os.getenv("MISTRALAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "No Mistral API key found. Put MISTRAL_API_KEY=... in your .env file."
        )
    return ChatMistralAI(model=model, temperature=temperature, api_key=api_key)

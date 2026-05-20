"""Shared Mistral helper, same as in 01_langchain_basics/_llm.py."""
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_PROJECT_ROOT / ".env")


def get_llm(model: str = "open-mistral-7b", temperature: float = 0.2):
    api_key = os.getenv("MISTRAL_API_KEY") or os.getenv("MISTRALAI_API_KEY")
    if not api_key:
        raise RuntimeError("No Mistral API key found. Put MISTRAL_API_KEY=... in your .env file.")
    return ChatMistralAI(model=model, temperature=temperature, api_key=api_key)

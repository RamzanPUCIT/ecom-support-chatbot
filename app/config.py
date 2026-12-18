"""Central settings. Values come from environment variables (see .env.example)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = BASE_DIR / "data" / "knowledge"
ORDERS_CSV = BASE_DIR / "data" / "orders.csv"

# Any OpenAI-compatible provider works: OpenAI, Groq (free tier), OpenRouter, Together...
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")

STORE_NAME = os.getenv("STORE_NAME", "NovaGear")
TOP_K = int(os.getenv("TOP_K", "3"))
# Below this retrieval score the bot does not guess; it offers a human agent.
MIN_SCORE = float(os.getenv("MIN_SCORE", "0.12"))

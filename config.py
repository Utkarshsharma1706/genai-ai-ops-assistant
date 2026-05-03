import os
from dotenv import load_dotenv

load_dotenv()

# ── API Keys ──────────────────────────────────────────────────────────────────
GROQ_API_KEY    = os.getenv("GROQ_API_KEY", "")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")

# ── LLM Settings ─────────────────────────────────────────────────────────────
GROQ_MODEL   = "llama-3.1-8b-instant"
MAX_TOKENS   = 1024
TEMPERATURE  = 0.2

# ── Execution Settings ───────────────────────────────────────────────────────
MAX_RETRIES      = 3
RETRY_DELAY      = 1.5   # seconds (doubles on each retry)
TOOL_TIMEOUT     = 10    # seconds per tool call
MAX_WORKERS      = 4     # parallel threads

# ── Memory Settings ───────────────────────────────────────────────────────────
HISTORY_FILE     = "logs/conversation_history.json"
MAX_HISTORY_TURNS = 10

# ── Available Tools ───────────────────────────────────────────────────────────
AVAILABLE_TOOLS = ["weather", "github", "wikipedia", "news", "calculate"]

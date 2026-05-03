# 🤖 AI Operations Assistant v2.0

A **multi-agent AI system** that converts natural language into real-time API results using a **Plan → Execute → Verify** pipeline powered by Groq's LLaMA 3.1.

---

## Architecture

```
User Input
    │
    ▼
┌─────────────┐    LLM-powered intent parsing + entity extraction
│  Planner    │──► Outputs structured JSON execution plan
│   Agent     │    (global city detection, multi-tool selection)
└─────────────┘
    │
    ▼ {"steps": [{"tool": "weather", "input": "Tokyo"}, ...]}
    │
┌─────────────┐    ThreadPoolExecutor — all tools run in parallel
│  Executor   │──► Per-tool retry with exponential backoff
│   Agent     │    Timeout protection per tool call
└─────────────┘
    │
    ▼ [{"weather": {...}}, {"github": {...}}, ...]
    │
┌─────────────┐    LLM formats + validates results
│  Verifier   │──► Includes conversation history context
│   Agent     │    Graceful fallback if LLM unavailable
└─────────────┘
    │
    ▼
Rich Terminal Output + Saved to Conversation Memory
```

---

## Features

| Feature | Description |
|---|---|
| 🧠 LLM-Powered Planning | Uses Groq LLaMA 3.1 to parse *any* natural language request — not hardcoded keyword matching |
| ⚡ Parallel Execution | All tools run simultaneously via `ThreadPoolExecutor` |
| 🔄 Retry Logic | Exponential backoff on API failures (configurable attempts) |
| 🌍 Global City Support | Detects city names worldwide, not just India |
| 🧠 Conversation Memory | Multi-turn history persisted to JSON across sessions |
| 🎨 Rich Terminal UI | Color-coded panels, spinners, and formatted output via `rich` |
| 📝 Structured Logging | All events logged to `logs/app.log` |
| 🛡️ Safe Calculator | Whitelist-based math evaluator — no `eval` on untrusted input |

---

## Tools

| Tool | API | Key Required | Description |
|---|---|---|---|
| 🌤 `weather` | OpenWeatherMap | ✅ | Temperature, humidity, wind, feels-like |
| 💻 `github` | GitHub REST API | ❌ | Top 3 repos with stars, forks, language |
| 📖 `wikipedia` | Wikipedia REST API | ❌ | Free summaries for any topic |
| 📰 `news` | GNews / NewsAPI | Optional | Latest headlines by topic |
| 🔢 `calculate` | Built-in | ❌ | Safe math expression evaluator |

---

## Tech Stack

- **LLM**: Groq API (LLaMA 3.1 8B Instant) — ultra-fast inference
- **Concurrency**: `concurrent.futures.ThreadPoolExecutor`
- **UI**: `rich` library — panels, spinners, colored output
- **HTTP**: `requests` with timeout + retry
- **Memory**: JSON-persisted conversation history
- **Config**: `python-dotenv` for secure credential management

---

## Setup

```bash
# 1. Clone the repo
git clone <your-github-link>
cd ai_ops_assistant

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env and add your API keys

# 5. Run
python app.py
```

---

## API Keys

| Key | Where to Get | Free Tier |
|---|---|---|
| `GROQ_API_KEY` | https://console.groq.com | ✅ Yes |
| `WEATHER_API_KEY` | https://openweathermap.org/api | ✅ Yes |
| `GNEWS_API_KEY` | https://gnews.io | ✅ 100 req/day |

---

## Example Prompts

```
Tell me weather in Tokyo and show best machine learning GitHub repos
What is quantum computing? Also get news about AI
Get weather in Paris and search Wikipedia for Eiffel Tower
Calculate sqrt(1764) + 50 * 2
Show weather in Mumbai, top Python repos and news about India
```

---

## Project Structure

```
ai_ops_assistant/
├── agents/
│   ├── planner.py       # LLM-powered task planning
│   ├── executor.py      # Parallel tool execution with retries
│   └── verifier.py      # LLM result formatting + validation
├── llm/
│   └── groq_client.py   # Groq API client with retry + streaming
├── tools/
│   ├── weather.py       # OpenWeatherMap integration
│   ├── github.py        # GitHub REST API
│   ├── wikipedia.py     # Wikipedia REST API (no key needed)
│   ├── news.py          # GNews / NewsAPI / BBC fallback
│   └── calculate.py     # Safe math evaluator
├── memory/
│   └── history.py       # JSON-persisted conversation memory
├── logs/                # Auto-created: app.log + history.json
├── config.py            # Central configuration
├── main.py              # CLI + Rich UI + conversation loop
├── app.py               # Entry point
├── requirements.txt
└── .env.example
```

---

## Author

**Utkarsh Gopal**  

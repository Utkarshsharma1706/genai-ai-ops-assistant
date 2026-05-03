import logging
import os
import sys
from dotenv import load_dotenv

load_dotenv()

# ── Logging Setup ─────────────────────────────────────────────────────────────
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log", encoding="utf-8"),
        # Console only shows WARNING+ to keep UI clean
        logging.StreamHandler(sys.stdout),
    ],
)
# Silence console for INFO — keep terminal clean for Rich UI
logging.getLogger().handlers[1].setLevel(logging.WARNING)

from agents.planner  import plan
from agents.executor import execute
from agents.verifier import verify
from memory.history  import ConversationMemory

# ── Try to import Rich; graceful fallback if not installed ────────────────────
try:
    from rich.console import Console
    from rich.panel   import Panel
    from rich.text    import Text
    from rich.rule    import Rule
    from rich.spinner import Spinner
    from rich import print as rprint
    from rich.status  import Status
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

# ── Constants ─────────────────────────────────────────────────────────────────
BANNER = """
╔══════════════════════════════════════════════════════════╗
║           🤖  AI Operations Assistant  v2.0              ║
║   Multi-Agent | LLM-Powered | Parallel Execution         ║
╚══════════════════════════════════════════════════════════╝
"""

HELP_TEXT = """
Commands:
  help      → Show this help message
  history   → Show conversation history
  clear     → Clear conversation history
  tools     → List available tools
  exit/quit → Exit the assistant

Example prompts:
  • Tell me weather in Tokyo and best Python GitHub repos
  • What is machine learning? Also show news about AI
  • Calculate sqrt(256) + 100
  • Get weather in Paris and search Wikipedia for Eiffel Tower
"""

TOOLS_TEXT = """
Available Tools:
  🌤  weather    – Current weather for any city worldwide
  💻  github     – Search top GitHub repositories
  📖  wikipedia  – Fetch Wikipedia summaries
  📰  news       – Latest headlines on any topic
  🔢  calculate  – Evaluate math expressions
"""


def main():
    console = Console() if RICH_AVAILABLE else None
    memory  = ConversationMemory()

    _print_banner(console)

    while True:
        task = _prompt(console)

        if not task:
            continue

        cmd = task.strip().lower()
        if cmd in ("exit", "quit", "q"):
            _print_goodbye(console)
            break
        elif cmd == "help":
            _print(console, HELP_TEXT, style="cyan")
            continue
        elif cmd == "history":
            _section(console, "📜 Conversation History")
            memory.display_summary()
            continue
        elif cmd == "clear":
            memory.clear()
            _print(console, "✓ History cleared.", style="green")
            continue
        elif cmd == "tools":
            _print(console, TOOLS_TEXT, style="yellow")
            continue

        # ── Main pipeline ────────────────────────────────────────────────────
        tools_used = []

        try:
            # 1. Plan
            _status(console, "🧠 Planning...")
            plan_result = plan(task)
            tools_used = [s["tool"] for s in plan_result.get("steps", [])]
            _print(console, f"  ↳ Tools selected: {', '.join(tools_used)}", style="dim")

            # 2. Execute
            _status(console, f"⚡ Executing {len(tools_used)} tool(s) in parallel...")
            exec_results = execute(plan_result)

            # 3. Verify
            _status(console, "✅ Verifying and formatting results...")
            final = verify(
                exec_results,
                original_task=task,
                history=memory.get_recent(3),
            )

            # 4. Display
            _section(console, "📋 Result")
            _print(console, final)

            # 5. Save to memory
            memory.add_turn(task, final, tools_used)

        except KeyboardInterrupt:
            _print(console, "\n⚠ Interrupted.", style="yellow")
        except Exception as e:
            _print(console, f"\n❌ Error: {e}", style="red bold")
            logging.exception("Pipeline error")


# ── UI Helpers ────────────────────────────────────────────────────────────────

def _print_banner(console):
    if RICH_AVAILABLE and console:
        console.print(Panel(BANNER.strip(), style="bold blue", expand=False))
    else:
        print(BANNER)

def _prompt(console) -> str:
    if RICH_AVAILABLE and console:
        console.print("\n[bold green]You >[/bold green] ", end="")
    else:
        print("\nYou > ", end="")
    try:
        return input().strip()
    except (EOFError, KeyboardInterrupt):
        return "exit"

def _print(console, text, style=None):
    if RICH_AVAILABLE and console:
        console.print(text, style=style)
    else:
        print(text)

def _section(console, title):
    if RICH_AVAILABLE and console:
        console.print(Rule(title, style="bold blue"))
    else:
        print(f"\n── {title} ──")

def _status(console, message):
    if RICH_AVAILABLE and console:
        console.print(f"[dim]{message}[/dim]")
    else:
        print(message)

def _print_goodbye(console):
    msg = "👋 Goodbye! Conversation saved to logs/conversation_history.json"
    if RICH_AVAILABLE and console:
        console.print(Panel(msg, style="bold green"))
    else:
        print(f"\n{msg}")


if __name__ == "__main__":
    main()

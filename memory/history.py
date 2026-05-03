import json
import os
import logging
from datetime import datetime
from config import HISTORY_FILE, MAX_HISTORY_TURNS

logger = logging.getLogger(__name__)


class ConversationMemory:
    """
    Manages persistent conversation history across sessions.
    Stores turns as JSON and provides context to the Verifier agent.
    """

    def __init__(self, filepath: str = HISTORY_FILE):
        self.filepath = filepath
        self.history: list[dict] = []
        self._load()

    def add_turn(self, task: str, result: str, tools_used: list = None):
        """Record a completed conversation turn."""
        turn = {
            "timestamp": datetime.now().isoformat(),
            "task":      task,
            "summary":   result[:300] + ("..." if len(result) > 300 else ""),
            "tools":     tools_used or [],
        }
        self.history.append(turn)

        # Cap history length
        if len(self.history) > MAX_HISTORY_TURNS:
            self.history = self.history[-MAX_HISTORY_TURNS:]

        self._save()
        logger.debug(f"Turn saved. History length: {len(self.history)}")

    def get_recent(self, n: int = 3) -> list:
        """Return the last N turns."""
        return self.history[-n:]

    def clear(self):
        """Wipe conversation history."""
        self.history = []
        self._save()
        logger.info("Conversation history cleared.")

    def display_summary(self):
        """Print a compact history summary to stdout."""
        if not self.history:
            print("  (No previous conversations)")
            return
        for i, turn in enumerate(self.history, 1):
            ts = turn["timestamp"][:16].replace("T", " ")
            tools = ", ".join(turn.get("tools", [])) or "none"
            print(f"  [{i}] {ts} | Tools: {tools}")
            print(f"       Q: {turn['task'][:70]}")

    def _save(self):
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=2, ensure_ascii=False)

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
                logger.info(f"Loaded {len(self.history)} history turns from {self.filepath}")
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Could not load history: {e}. Starting fresh.")
                self.history = []

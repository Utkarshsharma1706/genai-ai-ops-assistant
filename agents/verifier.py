import json
import logging
from llm.groq_client import ask_llm

logger = logging.getLogger(__name__)

VERIFIER_SYSTEM = """You are a professional AI assistant that formats and presents data clearly.

Your job:
1. Take raw tool results and format them into a clean, readable response.
2. Highlight key data points (temperatures, star counts, summaries, etc.).
3. Flag any errors gracefully and suggest fixes (e.g., "city not found — try a different spelling").
4. Keep the response concise but complete.
5. Use markdown formatting: headers (##), bullet points, and bold for emphasis.
6. End with a short one-line summary of what was found.
"""


def verify(results: list, original_task: str = "", history: list = None) -> str:
    """
    Use LLM to format and verify tool execution results.

    Args:
        results:       List of result dicts from the Executor.
        original_task: The user's original request (for context).
        history:       Optional list of past conversation turns.

    Returns:
        Formatted, human-readable response string.
    """
    history_context = ""
    if history:
        recent = history[-3:]  # Last 3 turns for context
        history_context = "\n\nRecent conversation history:\n" + "\n".join(
            f"- User: {t['task']}\n  Answer summary: {t['summary']}"
            for t in recent
        )

    prompt = (
        f"Original user request: \"{original_task}\"\n\n"
        f"Tool execution results:\n{json.dumps(results, indent=2)}"
        f"{history_context}\n\n"
        "Please format and present these results clearly."
    )

    try:
        return ask_llm(prompt, system=VERIFIER_SYSTEM)
    except Exception as e:
        logger.error(f"Verifier error: {e}")
        # Graceful fallback: return raw results formatted
        return _fallback_format(results)


def _fallback_format(results: list) -> str:
    """Simple fallback formatter if LLM is unavailable."""
    lines = ["## Results\n"]
    for item in results:
        for tool, data in item.items():
            lines.append(f"**{tool.upper()}**")
            if isinstance(data, dict):
                for k, v in data.items():
                    lines.append(f"  - {k}: {v}")
            else:
                lines.append(f"  {data}")
            lines.append("")
    return "\n".join(lines)

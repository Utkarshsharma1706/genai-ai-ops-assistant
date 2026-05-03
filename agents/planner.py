import json
import logging
import re
from llm.groq_client import ask_llm
from config import AVAILABLE_TOOLS

logger = logging.getLogger(__name__)

PLANNER_SYSTEM = """You are a task planning agent. Your job is to convert a user's natural language request into a structured JSON execution plan.

Available tools:
- weather:    Fetch current weather for a city. Input = city name (e.g., "London").
- github:     Search GitHub repositories. Input = search keyword (e.g., "machine learning").
- wikipedia:  Fetch a Wikipedia summary. Input = topic name (e.g., "neural networks").
- news:       Fetch top news headlines. Input = topic (e.g., "artificial intelligence").
- calculate:  Evaluate a math expression. Input = math expression (e.g., "sqrt(144) + 20").

Rules:
1. Return ONLY valid JSON — no markdown, no explanation, no extra text.
2. Extract city names globally (not just India). Default city = "London".
3. For GitHub, extract the most relevant keyword from the request.
4. For calculate, extract the math expression verbatim.
5. If the user asks for multiple things, include multiple steps.
6. If you cannot map the request to any tool, return an empty steps list.

Example response format:
{"steps": [{"tool": "weather", "input": "Paris"}, {"tool": "github", "input": "react"}]}
"""


def plan(task: str) -> dict:
    """
    Use LLM to convert a natural language task into a structured execution plan.

    Args:
        task: Raw user input string.

    Returns:
        Dict with a "steps" key containing list of {"tool": ..., "input": ...} dicts.
    """
    logger.info(f"Planning task: {task!r}")
    prompt = f'User request: "{task}"\n\nCreate a JSON execution plan.'

    try:
        raw = ask_llm(prompt, system=PLANNER_SYSTEM)
        plan_data = _extract_json(raw)

        # Validate tools
        valid_steps = [
            step for step in plan_data.get("steps", [])
            if step.get("tool") in AVAILABLE_TOOLS and step.get("input")
        ]

        if not valid_steps:
            logger.warning("Planner returned no valid steps, using fallback.")
            valid_steps = _fallback_plan(task)

        logger.info(f"Plan: {valid_steps}")
        return {"steps": valid_steps}

    except Exception as e:
        logger.error(f"Planner error: {e}")
        return {"steps": _fallback_plan(task)}


def _extract_json(text: str) -> dict:
    """Extract JSON from LLM response, handling markdown fences."""
    # Strip markdown code fences
    text = re.sub(r"```(?:json)?", "", text).strip()
    # Find the first {...} block
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group())
    raise ValueError(f"No JSON found in LLM response: {text!r}")


def _fallback_plan(task: str) -> list:
    """
    Lightweight keyword fallback if LLM planning fails.
    Supports global cities, not just India.
    """
    text = task.lower()
    steps = []

    # City detection (common world cities)
    city = "London"
    city_map = {
        "delhi": "Delhi", "mumbai": "Mumbai", "pune": "Pune",
        "chennai": "Chennai", "bangalore": "Bangalore", "hyderabad": "Hyderabad",
        "kolkata": "Kolkata", "new york": "New York", "london": "London",
        "paris": "Paris", "tokyo": "Tokyo", "sydney": "Sydney",
        "berlin": "Berlin", "dubai": "Dubai", "singapore": "Singapore",
    }
    for key, val in city_map.items():
        if key in text:
            city = val
            break

    if any(w in text for w in ["weather", "temperature", "climate", "forecast"]):
        steps.append({"tool": "weather", "input": city})

    if any(w in text for w in ["github", "repo", "repository", "code", "project"]):
        # Extract keyword after "about" or "for" or use default
        kw = "python"
        for w in ["javascript", "react", "machine learning", "ai", "rust", "java", "typescript"]:
            if w in text:
                kw = w
                break
        steps.append({"tool": "github", "input": kw})

    if any(w in text for w in ["wikipedia", "wiki", "what is", "explain", "about"]):
        steps.append({"tool": "wikipedia", "input": task.replace("what is", "").strip()})

    if any(w in text for w in ["news", "headline", "latest"]):
        topic = "technology"
        steps.append({"tool": "news", "input": topic})

    if any(ch in text for ch in ["+", "-", "*", "/", "calculate", "compute", "sqrt", "math"]):
        steps.append({"tool": "calculate", "input": task})

    return steps or [{"tool": "weather", "input": city}, {"tool": "github", "input": "python"}]

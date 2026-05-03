import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError

from tools.weather   import get_weather
from tools.github    import search_repos
from tools.wikipedia import search_wikipedia
from tools.news      import get_news
from tools.calculate import calculate
from config import MAX_WORKERS, TOOL_TIMEOUT, MAX_RETRIES, RETRY_DELAY

logger = logging.getLogger(__name__)

# Registry: maps tool name → callable
TOOL_REGISTRY = {
    "weather":   get_weather,
    "github":    search_repos,
    "wikipedia": search_wikipedia,
    "news":      get_news,
    "calculate": calculate,
}


def execute(plan: dict) -> list:
    """
    Execute all steps from the plan in parallel using a thread pool.
    Each step is retried up to MAX_RETRIES times on failure.

    Args:
        plan: Dict with "steps" list from the Planner agent.

    Returns:
        List of result dicts, one per step.
    """
    steps = plan.get("steps", [])
    if not steps:
        logger.warning("No steps to execute.")
        return [{"error": "No steps were planned."}]

    results = []
    futures_map = {}

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        for step in steps:
            tool_name = step.get("tool")
            tool_input = step.get("input")
            future = pool.submit(_run_with_retry, tool_name, tool_input)
            futures_map[future] = step

        for future in as_completed(futures_map, timeout=TOOL_TIMEOUT * len(steps)):
            step = futures_map[future]
            try:
                result = future.result(timeout=TOOL_TIMEOUT)
                results.append({step["tool"]: result})
                logger.info(f"✓ Tool '{step['tool']}' succeeded.")
            except TimeoutError:
                logger.error(f"Tool '{step['tool']}' timed out.")
                results.append({step["tool"]: {"error": "Tool timed out.", "input": step["input"]}})
            except Exception as e:
                logger.error(f"Tool '{step['tool']}' failed: {e}")
                results.append({step["tool"]: {"error": str(e), "input": step["input"]}})

    return results


def _run_with_retry(tool_name: str, tool_input: str) -> dict:
    """Run a tool with exponential-backoff retry on failure."""
    func = TOOL_REGISTRY.get(tool_name)
    if not func:
        raise ValueError(f"Unknown tool: '{tool_name}'")

    delay = RETRY_DELAY
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return func(tool_input)
        except Exception as e:
            logger.warning(f"[{tool_name}] attempt {attempt}/{MAX_RETRIES} failed: {e}")
            if attempt == MAX_RETRIES:
                raise
            time.sleep(delay)
            delay *= 2

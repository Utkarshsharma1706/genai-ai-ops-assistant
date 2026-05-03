import math
import re
import logging

logger = logging.getLogger(__name__)

# Allowed names for safe eval
SAFE_GLOBALS = {
    "__builtins__": {},
    "sqrt":  math.sqrt,
    "pow":   math.pow,
    "abs":   abs,
    "round": round,
    "floor": math.floor,
    "ceil":  math.ceil,
    "log":   math.log,
    "log10": math.log10,
    "sin":   math.sin,
    "cos":   math.cos,
    "tan":   math.tan,
    "pi":    math.pi,
    "e":     math.e,
}


def calculate(expression: str) -> dict:
    """
    Safely evaluate a mathematical expression.

    Args:
        expression: Math expression as string (e.g., "sqrt(144) + 20 * 2").

    Returns:
        Dict with "expression" and "result" keys.

    Raises:
        ValueError: If the expression is invalid or unsafe.
    """
    # Strip natural-language wrappers
    clean = _extract_expression(expression)

    # Safety check — only allow safe characters
    if not re.match(r'^[\d\s\+\-\*\/\(\)\.\,\_a-z]+$', clean, re.IGNORECASE):
        raise ValueError(f"Unsafe expression: '{clean}'. Only math operations allowed.")

    try:
        result = eval(clean, SAFE_GLOBALS, {})  # noqa: S307 — guarded by whitelist
        return {
            "expression": clean,
            "result":     round(result, 6) if isinstance(result, float) else result,
        }
    except ZeroDivisionError:
        raise ValueError("Division by zero.")
    except Exception as e:
        raise ValueError(f"Cannot evaluate '{clean}': {e}")


def _extract_expression(text: str) -> str:
    """
    Extract math expression from natural language.
    e.g., "calculate sqrt(144) + 20" → "sqrt(144) + 20"
    """
    # Remove common natural language prefixes
    prefixes = ["calculate", "compute", "what is", "what's", "solve", "evaluate", "math:", "="]
    clean = text.lower().strip()
    for prefix in prefixes:
        if clean.startswith(prefix):
            clean = clean[len(prefix):].strip()

    return clean.strip()

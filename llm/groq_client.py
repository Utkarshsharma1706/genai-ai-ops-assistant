import os
import time
import logging
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL, MAX_TOKENS, TEMPERATURE, MAX_RETRIES, RETRY_DELAY

logger = logging.getLogger(__name__)

_client = None

def get_client() -> Groq:
    """Lazy-initialize Groq client (singleton)."""
    global _client
    if _client is None:
        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set. Please check your .env file.")
        _client = Groq(api_key=GROQ_API_KEY)
    return _client


def ask_llm(prompt: str, system: str = None, stream: bool = False) -> str:
    """
    Call Groq LLM with automatic retry + exponential backoff.

    Args:
        prompt:  User message content.
        system:  Optional system prompt for role/context.
        stream:  If True, streams tokens to stdout in real-time.

    Returns:
        Full response string.
    """
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    delay = RETRY_DELAY
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            client = get_client()

            if stream:
                return _stream_response(client, messages)

            completion = client.chat.completions.create(
                model=GROQ_MODEL,
                messages=messages,
                temperature=TEMPERATURE,
                max_tokens=MAX_TOKENS,
            )
            return completion.choices[0].message.content

        except Exception as e:
            logger.warning(f"LLM attempt {attempt}/{MAX_RETRIES} failed: {e}")
            if attempt == MAX_RETRIES:
                raise RuntimeError(f"LLM failed after {MAX_RETRIES} attempts: {e}")
            time.sleep(delay)
            delay *= 2  # exponential backoff


def _stream_response(client: Groq, messages: list) -> str:
    """Stream tokens to stdout, return full response."""
    full_response = []
    with client.chat.completions.stream(
        model=GROQ_MODEL,
        messages=messages,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    ) as stream:
        for chunk in stream:
            delta = chunk.choices[0].delta.content or ""
            print(delta, end="", flush=True)
            full_response.append(delta)
    print()  # newline after stream
    return "".join(full_response)

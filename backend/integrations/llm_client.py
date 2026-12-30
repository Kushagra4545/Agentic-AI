from contextvars import ContextVar
from math import isfinite
from time import perf_counter, sleep

import requests

from backend.config import (
    GROQ_API_KEY,
    LLM_API_URL,
    LLM_MODEL
)

MAX_RETRIES = 3
groq_key_override = ContextVar("groq_key_override", default=None)

def chat_completion(
    messages: list,
    tools=None,
    metrics: dict | None = None
) -> dict:

    api_key = groq_key_override.get() or GROQ_API_KEY
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": LLM_MODEL,
        "messages": messages
    }

    if tools:

        payload["tools"] = tools
        payload["tool_choice"] = "auto"

    start_time = perf_counter()

    for attempt in range(MAX_RETRIES + 1):
        response = requests.post(
            LLM_API_URL,
            headers=headers,
            json=payload,
            timeout=60
        )

        if response.status_code != 429 or attempt == MAX_RETRIES:
            break

        try:
            delay = float(response.headers.get("Retry-After", ""))
        except ValueError:
            delay = -1

        if not isfinite(delay) or delay < 0:
            delay = 10 * 2**attempt

        print(f"Rate limited. Retry {attempt + 1}/{MAX_RETRIES} in {delay:g}s.")
        sleep(delay)

    response.raise_for_status()

    data = response.json()

    elapsed = perf_counter() - start_time

    if metrics is not None:

        metrics["llm_calls"] += 1
        metrics["llm_seconds"] += elapsed

        usage = data.get("usage")

        if usage:

            metrics["prompt_tokens"] += usage.get(
                "prompt_tokens", 0
            )

            metrics["completion_tokens"] += usage.get(
                "completion_tokens", 0
            )

            metrics["total_tokens"] += usage.get(
                "total_tokens", 0
            )

        else:

            metrics["usage_missing"] += 1

    return data["choices"][0]["message"]


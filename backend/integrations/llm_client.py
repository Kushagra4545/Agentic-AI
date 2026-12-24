import requests

from backend.config import (
    GROQ_API_KEY,
    LLM_API_URL,
    LLM_MODEL
)

def chat_completion(messages: list, tools = None) -> dict:

    if not GROQ_API_KEY: 
        raise ValueError("Invalid API KEY")

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-type": "application/json"
    }

    payload = {
        "model": LLM_MODEL,
        "messages": messages
    }

    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"

    response = requests.post(
        LLM_API_URL,
        headers=headers,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    return response.json()["choices"][0]["messages"]


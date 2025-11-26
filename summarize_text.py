# summarize_text.py
import requests
from config import OPENROUTER_API_KEY, OPENROUTER_MODEL


def summarize_text(text: str) -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": "You are a helpful research assistant."},
            {"role": "user", "content": f"Summarize the following text concisely:\n\n{text}"},
        ],
        "temperature": 0.5,
        "max_tokens": 2000,
    }
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    result = response.json()
    return result["choices"][0]["message"]["content"].strip()

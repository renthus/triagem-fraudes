"""Cliente HTTP REST para comunicação com o LLM institucional."""

import os
import requests
from dotenv import load_dotenv

from src.prompts import SYSTEM_PROMPT, build_user_prompt


def analyze_message(canal: str, mensagem: str, contexto: str = "") -> str:
    """Envia a mensagem ao LLM institucional via API REST e retorna o texto da resposta."""
    load_dotenv()

    api_url = os.getenv(
        "LLM_API_URL", "https://llm-internal.softex:9001/v1/chat/completions"
    )
    api_key = os.getenv("LLM_API_KEY", "")
    model = os.getenv("LLM_MODEL", "qwen3.5:9b-q4_K_M")
    timeout = int(os.getenv("LLM_TIMEOUT", "30"))

    headers = {
        "Content-Type": "application/json",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(canal, mensagem, contexto)},
        ],
        "temperature": 0.2,
    }

    response = requests.post(api_url, headers=headers, json=payload, timeout=timeout)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"].strip()

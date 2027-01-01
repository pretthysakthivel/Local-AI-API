import os

import httpx

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")


class OllamaError(Exception):
    """The local model could not provide a valid answer."""


def ask_model(question: str) -> str:
    try:
        response = httpx.post(
            f"{OLLAMA_URL}/api/generate",
            json={"model": MODEL, "prompt": question, "stream": False},
            timeout=300.0,
        )
        response.raise_for_status()
        answer = response.json()["response"]
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Empty model response")
        return answer.strip()
    except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
        raise OllamaError(
            "Ollama could not answer. Check that it is running and the configured model is installed."
        ) from exc

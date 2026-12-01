"""Cliente del modelo de lenguaje. Por defecto, Ollama en local (sin claves ni nube)."""
import os
from typing import Protocol

import httpx


class LLMError(Exception):
    pass


class LLMClient(Protocol):
    def generate(self, prompt: str) -> str: ...


class OllamaClient:
    def __init__(self, host: str | None = None, model: str | None = None, timeout: float = 120.0):
        self.host = (host or os.getenv("OLLAMA_HOST", "http://localhost:11434")).rstrip("/")
        self.model = model or os.getenv("OLLAMA_MODEL", "llama3.2")
        self.timeout = timeout

    def generate(self, prompt: str) -> str:
        try:
            r = httpx.post(
                f"{self.host}/api/generate",
                json={"model": self.model, "prompt": prompt, "stream": False},
                timeout=self.timeout,
            )
            r.raise_for_status()
            return r.json()["response"].strip()
        except (httpx.HTTPError, KeyError, ValueError) as e:
            raise LLMError(f"No se pudo obtener respuesta del modelo: {e}") from e

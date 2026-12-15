"""Yerel Ollama sunucusuyla konuşan küçük istemci."""
import os

import httpx

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:7b")


class LLMError(Exception):
    """Model servisine ulaşılamadığında ya da hata döndüğünde fırlatılır."""


class OllamaClient:
    def __init__(self, base_url: str = OLLAMA_URL, model: str = MODEL_NAME, timeout: float = 120.0):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def generate(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            # temperature=0: aynı girdiye mümkün olduğunca aynı cevap -> testler daha tekrarlanabilir
            "options": {"temperature": 0},
        }
        try:
            response = httpx.post(f"{self.base_url}/api/generate", json=payload, timeout=self.timeout)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise LLMError(f"Ollama isteği başarısız: {exc}") from exc
        return response.json().get("response", "").strip()

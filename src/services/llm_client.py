import httpx
from .config import settings
from .logger import logger


class LLMClient:
    def __init__(self):
        self.base_url = "http://localhost:11434"
        self.model = settings.OLLAMA_MODEL

    def evaluate(self, prompt: str) -> str:

        response = httpx.post(
            f"{self.base_url}/api/chat",
            json={
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a strict JSON generator. Return ONLY valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "options": {
                    "temperature": 0.1
                },
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        return response.json()["message"]["content"]

import httpx
from src.services.config import settings
from src.services.logger import logger


class EmbeddingClient:
    def __init__(self):
        self.base_url = "http://localhost:11434"
        self.model = settings.OLLAMA_MODEL

    def embed(self, text: str) -> list[float]:
        try:
            response = httpx.post(
                f"{self.base_url}/api/embeddings",
                json={
                    "model": self.model,
                    "prompt": text[:2000]  # Truncate long text
                },
                timeout=180  # Increased timeout for slow machines
            )
            response.raise_for_status()
            return response.json()["embedding"]
        except Exception as e:
            logger.warning(f"Embedding failed: {e}")
            # Return zero vector on failure (will be clustered together)
            return [0.0] * 384  # Common embedding dimension

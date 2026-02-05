import os
from pathlib import Path
from dataclasses import dataclass

# Load .env from project root
_env_path = Path(__file__).resolve().parent.parent.parent / ".env"
if _env_path.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(_env_path)
    except ImportError:
        # Read .env manually if python-dotenv not installed
        with open(_env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    os.environ.setdefault(key.strip(), val.strip())


def _env(key: str, default: str = "") -> str:
    return os.environ.get(key, default).strip()


def _env_int(key: str, default: int) -> int:
    val = os.environ.get(key, "").strip()
    return int(val) if val.isdigit() else default


def _env_bool(key: str, default: bool) -> bool:
    val = os.environ.get(key, "").strip().lower()
    if val in ("true", "1", "yes"):
        return True
    if val in ("false", "0", "no"):
        return False
    return default


@dataclass(frozen=True)
class Settings:
    # App
    APP_ENV: str
    LOG_LEVEL: str
    # Ollama
    OLLAMA_BASE_URL: str
    OLLAMA_MODEL: str
    # Digest
    GENAI_MAX_ITEMS_TO_EVALUATE: int
    GENAI_MIN_DIGEST_ITEMS: int
    GENAI_MAX_DIGEST_ITEMS: int
    # Telegram
    TELEGRAM_ENABLED: bool
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_CHAT_ID: str


settings = Settings(
    APP_ENV=_env("APP_ENV", "development"),
    LOG_LEVEL=_env("LOG_LEVEL", "INFO"),
    OLLAMA_BASE_URL=_env("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
    OLLAMA_MODEL=_env("OLLAMA_MODEL", "llama3:8b-instruct-q4_K_M"),
    GENAI_MAX_ITEMS_TO_EVALUATE=_env_int("GENAI_MAX_ITEMS_TO_EVALUATE", 8),
    GENAI_MIN_DIGEST_ITEMS=_env_int("GENAI_MIN_DIGEST_ITEMS", 5),
    GENAI_MAX_DIGEST_ITEMS=_env_int("GENAI_MAX_DIGEST_ITEMS", 6),
    TELEGRAM_ENABLED=_env_bool("TELEGRAM_ENABLED", True),
    TELEGRAM_BOT_TOKEN=_env("TELEGRAM_BOT_TOKEN", ""),
    TELEGRAM_CHAT_ID=_env("TELEGRAM_CHAT_ID", ""),
)

from datetime import datetime, timedelta
from typing import List
from ..models.item import IngestedItem

GENAI_KEYWORDS = {
    "llm", "gpt", "transformer", "agent",
    "ollama", "llama", "inference",
    "vector", "embedding", "rag"
}

MIN_ENGAGEMENT = 10
DEFAULT_HOURS = 24

def within_time_window(item: IngestedItem, hours: int) -> bool:
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    return item.timestamp >= cutoff


def has_min_engagement(item: IngestedItem) -> bool:
    return item.engagement >= MIN_ENGAGEMENT


def matches_keywords(item: IngestedItem) -> bool:
    text = f"{item.title} {item.content or ''}".lower()
    return any(keyword in text for keyword in GENAI_KEYWORDS)

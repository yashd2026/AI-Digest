from typing import List
from ..models.item import IngestedItem
from .filters import (
    within_time_window,
    has_min_engagement,
    matches_keywords,
)

def prefilter_genai_news(
    items: List[IngestedItem],
    hours: int = 24
) -> List[IngestedItem]:

    filtered = []

    for item in items:
        if not within_time_window(item, hours):
            continue
        if not has_min_engagement(item):
            continue
        if not matches_keywords(item):
            continue

        filtered.append(item)

    return filtered

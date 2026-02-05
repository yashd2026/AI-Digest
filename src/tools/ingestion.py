from typing import List
from .hackernews import HackerNewsAdapter
from .reddit import RedditAdapter
from .medium import MediumAdapter
from .product_hunt import ProductHuntAdapter
from .indie_hackers import IndieHackersAdapter
from ..services.repositories import insert_item
from ..services.logger import logger

def run_ingestion(hours: int = 24):
    adapters = [
        HackerNewsAdapter(),
        RedditAdapter(),
        MediumAdapter(),
        ProductHuntAdapter(),
        IndieHackersAdapter(),
    ]

    counts = {}
    for adapter in adapters:
        items = adapter.fetch_items(hours)
        for item in items:
            insert_item(item)
        if items:
            counts[adapter.name] = len(items)

    total = sum(counts.values())
    sources = ", ".join(f"{k}:{v}" for k, v in counts.items())
    logger.info(f"  → {total} items ({sources})")

import httpx
from datetime import datetime, timedelta
from typing import List
from .base import SourceAdapter
from ..models.item import IngestedItem
from ..services.logger import logger


class HackerNewsAdapter(SourceAdapter):
    name = "hackernews"
    BASE_URL = "https://hacker-news.firebaseio.com/v0"

    def fetch_items(self, hours: int) -> List[IngestedItem]:
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        items: List[IngestedItem] = []

        try:
            with httpx.Client(timeout=10) as client:
                story_ids = client.get(
                    f"{self.BASE_URL}/topstories.json"
                ).json()

                for story_id in story_ids[:50]:  # limit for now
                    story = client.get(
                        f"{self.BASE_URL}/item/{story_id}.json"
                    ).json()

                    if not story or story.get("type") != "story":
                        continue

                    ts = datetime.utcfromtimestamp(story["time"])
                    if ts < cutoff:
                        continue

                    items.append(
                        IngestedItem(
                            source=self.name,
                            title=story.get("title", ""),
                            content=story.get("text"),
                            url=story.get("url", f"https://news.ycombinator.com/item?id={story_id}"),
                            timestamp=ts,
                            engagement=story.get("score", 0)
                        )
                    )

        except Exception as e:
            logger.error(f"HN failed: {e}")

        return items

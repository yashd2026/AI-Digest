import httpx
from datetime import datetime, timedelta
from typing import List
from .base import SourceAdapter
from ..models.item import IngestedItem
from ..services.logger import logger

# Reddit requires a descriptive User-Agent (see https://github.com/reddit-archive/reddit/wiki/API)
USER_AGENT = "AI_Digest/1.0 (genai news aggregator)"


class RedditAdapter(SourceAdapter):
    name = "reddit"
    BASE_URL = "https://www.reddit.com"
    # Subreddits relevant to AI, tech, and products
    SUBREDDITS = [
        "MachineLearning",
        "artificial",
        "LocalLLaMA",
        "singularity",
        "programming",
        "startups",
        "SideProject",
    ]

    def fetch_items(self, hours: int) -> List[IngestedItem]:
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        items: List[IngestedItem] = []
        headers = {"User-Agent": USER_AGENT}

        try:
            with httpx.Client(timeout=15, headers=headers) as client:
                for sub in self.SUBREDDITS:
                    try:
                        r = client.get(
                            f"{self.BASE_URL}/r/{sub}/top.json",
                            params={"limit": 25, "t": "day"},
                        )
                        r.raise_for_status()
                        data = r.json()
                    except Exception:
                        continue

                    for child in data.get("data", {}).get("children", []):
                        post = child.get("data", {})
                        if not post:
                            continue
                        created = datetime.utcfromtimestamp(post.get("created_utc", 0))
                        if created < cutoff:
                            continue
                        title = post.get("title", "").strip()
                        if not title:
                            continue
                        url = post.get("url", "")
                        if not url.startswith("http"):
                            url = f"{self.BASE_URL}{post.get('permalink', '')}"
                        engagement = post.get("score", 0) + (post.get("num_comments", 0) * 2)
                        items.append(
                            IngestedItem(
                                source=f"{self.name}:r/{sub}",
                                title=title,
                                content=post.get("selftext") or None,
                                url=url,
                                timestamp=created,
                                engagement=engagement,
                            )
                        )
        except Exception:
            pass

        return items

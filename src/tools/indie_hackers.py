import httpx
from datetime import datetime, timedelta
from typing import List
from .base import SourceAdapter
from ..models.item import IngestedItem
from ..services.logger import logger

# Unofficial Indie Hackers feed (feed.indiehackers.world) - JSON and RSS
POSTS_JSON_URL = "https://feed.indiehackers.world/posts.json"
TOP_WEEK_JSON_URL = "https://feed.indiehackers.world/top/week/posts.json"


def _parse_ih_date(s: str | None) -> datetime:
    if not s:
        return datetime.utcnow()
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return datetime.utcnow()


class IndieHackersAdapter(SourceAdapter):
    name = "indiehackers"

    def fetch_items(self, hours: int) -> List[IngestedItem]:
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        items: List[IngestedItem] = []
        seen: set[str] = set()

        for url in (TOP_WEEK_JSON_URL, POSTS_JSON_URL):
            try:
                with httpx.Client(timeout=15) as client:
                    r = client.get(url)
                    r.raise_for_status()
                    data = r.json()
            except Exception:
                continue

            # Response can be { "posts": [ ... ] } or direct list
            raw_posts = data.get("posts", data) if isinstance(data, dict) else data
            if not isinstance(raw_posts, list):
                continue

            for post in raw_posts:
                if not isinstance(post, dict):
                    continue
                link = post.get("url") or post.get("link") or post.get("id") or ""
                if not link or link in seen:
                    continue
                seen.add(link)

                title = (post.get("title") or post.get("name") or "").strip()
                if not title:
                    continue

                created = _parse_ih_date(post.get("created_at") or post.get("published") or post.get("date"))
                if created < cutoff:
                    continue

                body = post.get("body") or post.get("content") or post.get("description") or ""
                if isinstance(body, str) and len(body) > 2000:
                    body = body[:2000]

                # Engagement: comments/replies count if available
                engagement = int(post.get("comments_count") or post.get("replies_count") or post.get("votes") or 0)

                items.append(
                    IngestedItem(
                        source=self.name,
                        title=title,
                        content=body or None,
                        url=link,
                        timestamp=created,
                        engagement=engagement,
                    )
                )
            # Prefer top/week; if we got enough from first URL, skip second to avoid dupes
            if items:
                break

        return items

import os
import httpx
from datetime import datetime, timedelta
from typing import List
from .base import SourceAdapter
from ..models.item import IngestedItem
from ..services.logger import logger

PRODUCT_HUNT_GRAPHQL = "https://api.producthunt.com/v2/api/graphql"

QUERY = """
query DailyPosts {
  posts(first: 30, order: VOTES) {
    edges {
      node {
        id
        name
        tagline
        slug
        url
        votesCount
        createdAt
        description
      }
    }
  }
}
"""


class ProductHuntAdapter(SourceAdapter):
    name = "producthunt"

    def fetch_items(self, hours: int) -> List[IngestedItem]:
        token = os.environ.get("PRODUCT_HUNT_API_TOKEN", "").strip()
        if not token:
            return []

        cutoff = datetime.utcnow() - timedelta(hours=hours)
        items: List[IngestedItem] = []

        try:
            with httpx.Client(timeout=15) as client:
                r = client.post(
                    PRODUCT_HUNT_GRAPHQL,
                    json={"query": QUERY},
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/json",
                    },
                )
                r.raise_for_status()
                data = r.json()
        except Exception:
            return items

        edges = (data.get("data") or {}).get("posts", {}).get("edges", [])
        for edge in edges:
            node = edge.get("node", {})
            if not node:
                continue
            created_str = node.get("createdAt")
            if created_str:
                try:
                    # ISO format
                    ts = datetime.fromisoformat(created_str.replace("Z", "+00:00"))
                except Exception:
                    ts = datetime.utcnow()
            else:
                ts = datetime.utcnow()
            if ts < cutoff:
                continue

            name = (node.get("name") or "").strip()
            tagline = (node.get("tagline") or "").strip()
            title = f"{name}: {tagline}" if name and tagline else (name or tagline or "Product Hunt")
            url = node.get("url") or f"https://www.producthunt.com/posts/{node.get('slug', '')}"

            items.append(
                IngestedItem(
                    source=self.name,
                    title=title,
                    content=node.get("description") or None,
                    url=url,
                    timestamp=ts,
                    engagement=int(node.get("votesCount") or 0),
                )
            )

        return items

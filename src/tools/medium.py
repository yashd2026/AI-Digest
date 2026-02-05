import httpx
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import List
from .base import SourceAdapter
from ..models.item import IngestedItem
from ..services.logger import logger

# RSS namespace commonly used by Medium
RSS_NS = {"dc": "http://purl.org/dc/elements/1.1/", "content": "http://purl.org/rss/1.0/modules/content/"}


def _parse_rss_date(s: str) -> datetime | None:
    if not s:
        return None
    s = s.strip()
    # Strip timezone suffix for simpler parsing
    for strip in (" GMT", " +0000", " -0000", "Z", " +00:00"):
        if s.endswith(strip):
            s = s[: -len(strip)].strip()
            break
    for fmt in (
        "%a, %d %b %Y %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%d %b %Y %H:%M:%S",
    ):
        try:
            return datetime.strptime(s[:25], fmt)
        except ValueError:
            continue
    return None


class MediumAdapter(SourceAdapter):
    name = "medium"
    BASE_URL = "https://medium.com/feed"
    # Tags relevant to AI and tech
    TAGS = ["artificial-intelligence", "machine-learning", "generative-ai", "startup", "technology"]

    def fetch_items(self, hours: int) -> List[IngestedItem]:
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        items: List[IngestedItem] = []
        seen_urls: set[str] = set()

        try:
            with httpx.Client(timeout=15) as client:
                for tag in self.TAGS:
                    try:
                        url = f"{self.BASE_URL}/tag/{tag}"
                        r = client.get(url)
                        r.raise_for_status()
                        root = ET.fromstring(r.text)
                    except Exception:
                        continue

                    # RSS 2.0: channel > item; Atom: entry
                    for node in root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry"):
                        link_el = node.find("link") or node.find("{http://www.w3.org/2005/Atom}link")
                        link = link_el.text if link_el is not None else (link_el.get("href") if link_el is not None else "")
                        if not link or link in seen_urls:
                            continue
                        seen_urls.add(link)

                        title_el = node.find("title") or node.find("{http://www.w3.org/2005/Atom}title")
                        title = (title_el.text or "").strip() if title_el is not None else ""
                        if not title:
                            continue

                        pub_el = (
                            node.find("pubDate")
                            or node.find("published")
                            or node.find("{http://www.w3.org/2005/Atom}published")
                        )
                        pub_str = pub_el.text if pub_el is not None and pub_el.text else ""
                        ts = _parse_rss_date(pub_str)
                        if ts and ts < cutoff:
                            continue
                        if not ts:
                            ts = datetime.utcnow()

                        desc_el = (
                            node.find("description")
                            or node.find("content")
                            or node.find("{http://purl.org/rss/1.0/modules/content/}encoded")
                            or node.find("{http://www.w3.org/2005/Atom}summary")
                            or node.find("{http://www.w3.org/2005/Atom}content")
                        )
                        content = (desc_el.text or "").strip()[:2000] if desc_el is not None else None

                        items.append(
                            IngestedItem(
                                source=f"{self.name}:{tag}",
                                title=title,
                                content=content or None,
                                url=link,
                                timestamp=ts,
                                engagement=0,
                            )
                        )
        except Exception:
            pass

        return items

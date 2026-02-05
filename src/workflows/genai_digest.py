from ..services.repositories import fetch_cluster_items, fetch_top_items_by_engagement, fetch_kept_genai_items
from ..services.config import settings
from .genai_summarizer import summarize_item
from .digest_builder import build_digest
from ..services.logger import logger


def run_simple_digest():
    """
    Build digest directly from evaluated items + top engagement items.
    Skips slow clustering step for faster pipeline.
    """
    entries = []
    seen_titles: set[str] = set()
    min_items = getattr(settings, "GENAI_MIN_DIGEST_ITEMS", 5)
    max_items = getattr(settings, "GENAI_MAX_DIGEST_ITEMS", 6)

    kept_items = fetch_kept_genai_items()

    for row in kept_items:
        if len(entries) >= max_items:
            break
        item = dict(row)
        title = (item.get("title") or "").strip()
        if not title or title.lower() in seen_titles:
            continue
        seen_titles.add(title.lower())

        summary = summarize_item(item)

        entries.append({
            "title": title,
            "summary": summary,
            "url": item.get("url", "")
        })

    # Fallback: if not enough items, add top engagement items
    if len(entries) < min_items:
        top_items = fetch_top_items_by_engagement(limit=min_items * 2)

        for row in top_items:
            if len(entries) >= min_items:
                break
            item = dict(row)
            title = (item.get("title") or "").strip()
            if not title or title.lower() in seen_titles:
                continue
            seen_titles.add(title.lower())

            summary = summarize_item(item)

            entries.append({
                "title": title,
                "summary": summary,
                "url": item.get("url", "")
            })

    build_digest(entries)
    logger.info(f"  → Generated {len(entries)} summaries")


def run_genai_digest(clusters):
    logger.info("Building GENAI_NEWS digest...")

    entries = []
    seen_titles: set[str] = set()
    min_items = getattr(settings, "GENAI_MIN_DIGEST_ITEMS", 5)

    # First, get items from clusters (evaluated items)
    for cluster in clusters:
        rows = fetch_cluster_items(cluster)
        if not rows:
            continue

        best = dict(rows[0])  # sqlite3.Row doesn't have .get(); convert to dict
        title = (best.get("title") or "").strip()

        # Deduplicate by title: only keep the first occurrence
        if title.lower() in seen_titles:
            continue
        seen_titles.add(title.lower())

        logger.info("Generating summary...")
        summary = summarize_item(best)

        entries.append({
            "title": title,
            "summary": summary,
            "url": best.get("url", "")
        })

    # Fallback: if not enough items, add top engagement items
    if len(entries) < min_items:
        logger.info(f"Only {len(entries)} items from clusters, adding top engagement items...")
        top_items = fetch_top_items_by_engagement(limit=min_items * 2)
        
        for row in top_items:
            if len(entries) >= min_items:
                break
            item = dict(row)
            title = (item.get("title") or "").strip()
            if title.lower() in seen_titles:
                continue
            seen_titles.add(title.lower())

            logger.info("Generating summary...")
            summary = summarize_item(item)

            entries.append({
                "title": title,
                "summary": summary,
                "url": item.get("url", "")
            })

    build_digest(entries)

    logger.info(f"Digest generated successfully with {len(entries)} items ✅")

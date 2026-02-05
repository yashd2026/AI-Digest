from datetime import datetime

from .database import db
from ..models.item import IngestedItem
import json

def insert_item(item: IngestedItem):
    db.execute(
        """
        INSERT OR IGNORE INTO items
        (source, title, content, url, timestamp, engagement)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            item.source,
            item.title,
            item.content,
            item.url,
            item.timestamp,
            item.engagement,
        ),
    )
    


def fetch_items(limit: int = 10):
    rows = db.execute(
        "SELECT * FROM items ORDER BY timestamp DESC LIMIT ?",
        (limit,)
    ).fetchall()
    return rows

def fetch_items_for_filtering(hours: int):
    rows = db.execute(
        """
        SELECT * FROM items
        WHERE timestamp >= datetime('now', ?)
        """,
        (f"-{hours} hours",)
    ).fetchall()

    return [
        IngestedItem(
            id=row["id"],
            source=row["source"],
            title=row["title"],
            content=row["content"],
            url=row["url"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
            engagement=row["engagement"],
        )
        for row in rows
    ]


def insert_evaluation(item_id: int, persona: str, evaluation):
    db.execute(
        """
        INSERT INTO evaluations
        (item_id, persona, relevance_score, decision, metadata)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            item_id,
            persona,
            evaluation.relevance_score,
            evaluation.decision,
            json.dumps(evaluation.dict()),
        )
    )

def fetch_kept_genai_items():
    rows = db.execute(
        """
        SELECT i.id, i.title, i.content, i.url, e.metadata, e.relevance_score
        FROM evaluations e
        JOIN items i ON e.item_id = i.id
        WHERE e.persona = 'GENAI_NEWS'
          AND e.decision = 'keep'
        ORDER BY e.relevance_score DESC
        """
    ).fetchall()

    return rows

def insert_cluster(label: str, item_ids: list[int]):
    db.execute(
        """
        INSERT INTO clusters (label, item_ids)
        VALUES (?, ?)
        """,
        (label, ",".join(map(str, item_ids)))
    )

def fetch_cluster_items(cluster_item_ids: list[int]):
    placeholders = ",".join("?" for _ in cluster_item_ids)

    rows = db.execute(
        f"""
        SELECT
            i.id,
            i.title,
            i.content,
            i.url,
            e.metadata,
            e.relevance_score
        FROM items i
        JOIN evaluations e ON e.item_id = i.id
        WHERE i.id IN ({placeholders})
        ORDER BY e.relevance_score DESC
        """,
        tuple(cluster_item_ids)
    ).fetchall()

    return rows


def fetch_top_items_by_engagement(limit: int = 10, hours: int = 24):
    """Fetch top items by engagement score as fallback for digest."""
    rows = db.execute(
        """
        SELECT id, title, content, url, engagement
        FROM items
        WHERE timestamp >= datetime('now', ?)
        ORDER BY engagement DESC
        LIMIT ?
        """,
        (f"-{hours} hours", limit)
    ).fetchall()
    return rows

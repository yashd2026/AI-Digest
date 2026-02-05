from .database import db
from .logger import logger

def create_tables():

    db.execute("""
    CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source TEXT NOT NULL,
        title TEXT NOT NULL,
        content TEXT,
        url TEXT UNIQUE,
        timestamp DATETIME,
        engagement INTEGER
    )
    """)

    db.execute("""
    CREATE TABLE IF NOT EXISTS evaluations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_id INTEGER,
        persona TEXT,
        relevance_score REAL,
        decision TEXT,
        metadata JSON,
        FOREIGN KEY(item_id) REFERENCES items(id)
    )
    """)

    db.execute("""
    CREATE TABLE IF NOT EXISTS clusters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        label TEXT,
        item_ids TEXT
    )
    """)

    db.execute("""
    CREATE TABLE IF NOT EXISTS digests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        persona TEXT,
        date DATE,
        content TEXT
    )
    """)

    db.execute("""
    CREATE TABLE IF NOT EXISTS deliveries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        digest_id INTEGER,
        channel TEXT,
        status TEXT,
        timestamp DATETIME,
        FOREIGN KEY(digest_id) REFERENCES digests(id)
    )
    """)

    db.commit()

import sqlite3
from pathlib import Path
from .logger import logger

DB_PATH = Path("data/intelligence.db")


class Database:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row

    def execute(self, query: str, params: tuple = ()):
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        self.conn.commit()
        return cursor

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()


db = Database()

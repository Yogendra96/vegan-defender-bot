import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ReplyDatabase:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS replies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tweet_id TEXT UNIQUE NOT NULL,
                    tweet_text TEXT NOT NULL,
                    author_handle TEXT NOT NULL,
                    response_text TEXT NOT NULL,
                    response_type TEXT NOT NULL,
                    myth_key TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    posted_at TEXT,
                    created_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tweet_id TEXT NOT NULL,
                    tweet_text TEXT NOT NULL,
                    author_handle TEXT,
                    author_followers INTEGER DEFAULT 0,
                    response_text TEXT NOT NULL,
                    response_type TEXT NOT NULL,
                    myth_key TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TEXT NOT NULL
                )
            """)

    def is_already_replied(self, tweet_id: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT 1 FROM replies WHERE tweet_id = ?", (tweet_id,)
            ).fetchone()
            return row is not None

    def is_already_queued(self, tweet_id: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT 1 FROM queue WHERE tweet_id = ? AND status = 'pending'",
                (tweet_id,),
            ).fetchone()
            return row is not None

    def add_to_queue(
        self,
        tweet_id: str,
        tweet_text: str,
        author_handle: str,
        author_followers: int,
        response_text: str,
        response_type: str,
        myth_key: str,
        confidence: float,
    ):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO queue
                    (tweet_id, tweet_text, author_handle, author_followers,
                     response_text, response_type, myth_key, confidence, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tweet_id,
                    tweet_text,
                    author_handle,
                    author_followers,
                    response_text,
                    response_type,
                    myth_key,
                    confidence,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

    def get_pending_queue(self) -> list[dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM queue WHERE status = 'pending' ORDER BY confidence DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    def approve_reply(self, queue_id: int) -> dict[str, Any] | None:
        now = datetime.now(timezone.utc).isoformat()
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM queue WHERE id = ?", (queue_id,)
            ).fetchone()
            if not row:
                return None
            conn.execute(
                "UPDATE queue SET status = 'approved' WHERE id = ?", (queue_id,)
            )
            cursor = conn.execute(
                """
                INSERT INTO replies
                    (tweet_id, tweet_text, author_handle, response_text,
                     response_type, myth_key, status, posted_at, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 'pending', ?, ?)
                """,
                (
                    row[1],
                    row[2],
                    row[3],
                    row[5],
                    row[6],
                    row[7],
                    now,
                    now,
                ),
            )
            return {
                "queue_id": queue_id,
                "tweet_id": row[1],
                "response_text": row[5],
                "reply_id": cursor.lastrowid,
            }

    def mark_posted(self, reply_id: int, status: str = "posted"):
        now = datetime.now(timezone.utc).isoformat()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE replies SET status = ?, posted_at = ? WHERE id = ?",
                (status, now, reply_id),
            )

    def reject_reply(self, queue_id: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE queue SET status = 'rejected' WHERE id = ?", (queue_id,)
            )


class JsonQueue:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            self._write([])

    def _read(self) -> list[dict]:
        return json.loads(self.path.read_text())

    def _write(self, data: list[dict]):
        self.path.write_text(json.dumps(data, indent=2))

    def add(self, item: dict):
        data = self._read()
        data.append(item)
        self._write(data)

    def get_pending(self) -> list[dict]:
        return [x for x in self._read() if x.get("status") == "pending"]

    def approve(self, tweet_id: str):
        data = self._read()
        for item in data:
            if item["tweet_id"] == tweet_id and item.get("status") == "pending":
                item["status"] = "approved"
        self._write(data)

    def reject(self, tweet_id: str):
        data = self._read()
        for item in data:
            if item["tweet_id"] == tweet_id and item.get("status") == "pending":
                item["status"] = "rejected"
        self._write(data)

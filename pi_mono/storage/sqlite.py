"""SQLite-based message storage for Pi-Mono."""

import sqlite3
import asyncio
from typing import Optional
from pathlib import Path

from ..core import Storage, Message


class SQLiteStorage(Storage):
    """SQLite implementation of the Storage interface."""

    def __init__(self, db_path: str = "agent_history.db"):
        self.db_path = Path(db_path)
        self._conn: Optional[sqlite3.Connection] = None
        self._lock = asyncio.Lock()

    def _get_connection(self) -> sqlite3.Connection:
        """Get or create database connection."""
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
            self._conn.row_factory = sqlite3.Row
            self._init_db()
        return self._conn

    def _init_db(self) -> None:
        """Initialize database schema."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                role TEXT NOT NULL,
                channel TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                metadata TEXT
            )
        """)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_channel ON messages(channel)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON messages(timestamp)")
        conn.commit()

    async def save_message(self, message: Message) -> None:
        """Save a message to SQLite."""
        async with self._lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT OR REPLACE INTO messages 
                (id, content, role, channel, timestamp, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    message.id,
                    message.content,
                    message.role,
                    message.channel,
                    message.timestamp.isoformat(),
                    str(message.metadata),
                ),
            )
            conn.commit()

    async def get_history(self, limit: int = 100) -> list[Message]:
        """Get message history from SQLite."""
        async with self._lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, content, role, channel, timestamp, metadata
                FROM messages
                ORDER BY timestamp DESC
                LIMIT ?
                """,
                (limit,),
            )
            rows = cursor.fetchall()
            return [
                Message(
                    id=row["id"],
                    content=row["content"],
                    role=row["role"],
                    channel=row["channel"],
                    timestamp=row["timestamp"],
                    metadata=eval(row["metadata"]) if row["metadata"] else {},
                )
                for row in rows
            ]

    async def get_channel_history(self, channel: str, limit: int = 100) -> list[Message]:
        """Get history for a specific channel."""
        async with self._lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, content, role, channel, timestamp, metadata
                FROM messages
                WHERE channel = ?
                ORDER BY timestamp DESC
                LIMIT ?
                """,
                (channel, limit),
            )
            rows = cursor.fetchall()
            return [
                Message(
                    id=row["id"],
                    content=row["content"],
                    role=row["role"],
                    channel=row["channel"],
                    timestamp=row["timestamp"],
                    metadata=eval(row["metadata"]) if row["metadata"] else {},
                )
                for row in rows
            ]

    async def close(self) -> None:
        """Close the database connection."""
        async with self._lock:
            if self._conn:
                self._conn.close()
                self._conn = None

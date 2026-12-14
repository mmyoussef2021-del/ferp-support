"""تسجيل المحادثات والأسئلة في SQLite."""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .config import settings


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect() -> sqlite3.Connection:
    settings.ensure_dirs()
    conn = sqlite3.connect(settings.sqlite_path, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_schema() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                channel TEXT DEFAULT 'web',
                client TEXT DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                sources TEXT DEFAULT '[]',
                confidence REAL DEFAULT 0,
                answered INTEGER DEFAULT 0,
                provider TEXT DEFAULT '',
                latency_ms INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT NOT NULL,
                value TEXT NOT NULL,
                comment TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS support_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT,
                name TEXT DEFAULT '',
                phone TEXT DEFAULT '',
                note TEXT DEFAULT '',
                question TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS unanswered (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT,
                question TEXT NOT NULL,
                confidence REAL DEFAULT 0,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_messages_conv ON messages(conversation_id);
            """
        )
        conn.commit()


def create_conversation(channel: str = "web", client: str = "") -> str:
    cid = f"conv-{uuid.uuid4().hex[:12]}"
    with connect() as conn:
        conn.execute(
            "INSERT INTO conversations (id, created_at, channel, client) VALUES (?,?,?,?)",
            (cid, _now(), channel, client[:200]),
        )
        conn.commit()
    return cid


def conversation_exists(cid: str) -> bool:
    with connect() as conn:
        row = conn.execute("SELECT 1 FROM conversations WHERE id = ?", (cid,)).fetchone()
    return bool(row)


def log_message(
    conversation_id: str,
    role: str,
    content: str,
    sources: Optional[list] = None,
    confidence: float = 0.0,
    answered: bool = False,
    provider: str = "",
    latency_ms: int = 0,
) -> str:
    mid = f"msg-{uuid.uuid4().hex[:12]}"
    with connect() as conn:
        conn.execute(
            """INSERT INTO messages
               (id, conversation_id, role, content, sources, confidence, answered, provider, latency_ms, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (
                mid, conversation_id, role, content,
                json.dumps(sources or [], ensure_ascii=False),
                float(confidence), 1 if answered else 0, provider, int(latency_ms), _now(),
            ),
        )
        conn.commit()
    return mid


def log_unanswered(conversation_id: str, question: str, confidence: float) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO unanswered (conversation_id, question, confidence, created_at) VALUES (?,?,?,?)",
            (conversation_id, question, float(confidence), _now()),
        )
        conn.commit()


def recent_messages(conversation_id: str, limit: int = 6) -> list[dict]:
    """آخر رسائل المحادثة (الأقدم أولًا) — تُستخدم لسياق الحوار وإعادة صياغة السؤال."""
    with connect() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """SELECT role, content FROM messages
               WHERE conversation_id = ?
               ORDER BY created_at DESC, rowid DESC LIMIT ?""",
            (conversation_id, int(limit)),
        ).fetchall()
    return [dict(r) for r in reversed(rows)]


def log_feedback(message_id: str, value: str, comment: str = "") -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO feedback (message_id, value, comment, created_at) VALUES (?,?,?,?)",
            (message_id, value, comment[:1000], _now()),
        )
        conn.commit()


def log_support_request(
    conversation_id: str, name: str = "", phone: str = "", note: str = "", question: str = ""
) -> None:
    with connect() as conn:
        conn.execute(
            """INSERT INTO support_requests (conversation_id, name, phone, note, question, created_at)
               VALUES (?,?,?,?,?,?)""",
            (conversation_id, name[:120], phone[:40], note[:1000], question[:1000], _now()),
        )
        conn.commit()


def stats() -> dict:
    with connect() as conn:
        def one(sql: str, *args):
            row = conn.execute(sql, args).fetchone()
            return row[0] if row else 0

        total_questions = one("SELECT count(*) FROM messages WHERE role = 'user'")
        answered = one("SELECT count(*) FROM messages WHERE role = 'assistant' AND answered = 1")
        return {
            "conversations": one("SELECT count(*) FROM conversations"),
            "questions": total_questions,
            "answered": answered,
            "unanswered": one("SELECT count(*) FROM unanswered"),
            "support_requests": one("SELECT count(*) FROM support_requests"),
            "feedback_positive": one("SELECT count(*) FROM feedback WHERE value = 'up'"),
            "feedback_negative": one("SELECT count(*) FROM feedback WHERE value = 'down'"),
        }


def recent_unanswered(limit: int = 20) -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT question, confidence, created_at FROM unanswered ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]

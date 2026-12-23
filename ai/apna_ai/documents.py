"""Local text search over the user's documents (SQLite full-text search, no embeddings yet)."""

import re
import sqlite3
import threading
from pathlib import Path

CHUNK_LINES = 30
CHUNK_CHARS = 1500


def _chunks(text: str) -> list[tuple[int, str]]:
    """Split text into (first line number, text) pieces."""
    out: list[tuple[int, str]] = []
    start, buf, size = 1, [], 0
    for number, line in enumerate(text.splitlines(), 1):
        for i in range(0, max(len(line), 1), CHUNK_CHARS):
            piece = line[i : i + CHUNK_CHARS]
            if buf and (len(buf) >= CHUNK_LINES or size + len(piece) > CHUNK_CHARS):
                out.append((start, "\n".join(buf)))
                buf, size = [], 0
            if not buf:
                start = number
            buf.append(piece)
            size += len(piece)
    if buf:
        out.append((start, "\n".join(buf)))
    return [(n, c) for n, c in out if c.strip()]


class Documents:
    def __init__(self, path: Path | str = ":memory:"):
        self._lock = threading.Lock()
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._db.execute("PRAGMA secure_delete=ON")
        self._db.executescript(
            """
            CREATE TABLE IF NOT EXISTS doc(
              id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, private INTEGER NOT NULL);
            CREATE VIRTUAL TABLE IF NOT EXISTS chunk USING fts5(
              text, doc UNINDEXED, line UNINDEXED, tokenize="unicode61 categories 'L* N* Co Mn Mc'");
            INSERT INTO chunk(chunk, rank) VALUES('secure-delete', 1);
            """
        )

    def add(self, name: str, text: str, private: bool = True) -> int:
        pieces = _chunks(text)
        with self._lock, self._db:
            self._remove(name)
            doc = self._db.execute("INSERT INTO doc(name, private) VALUES(?, ?)", (name, private)).lastrowid
            self._db.executemany(
                "INSERT INTO chunk(text, doc, line) VALUES(?, ?, ?)", [(t, doc, n) for n, t in pieces]
            )
        return len(pieces)

    def _remove(self, name: str) -> bool:
        row = self._db.execute("SELECT id FROM doc WHERE name = ?", (name,)).fetchone()
        if row:
            self._db.execute("DELETE FROM chunk WHERE doc = ?", row)
            self._db.execute("DELETE FROM doc WHERE id = ?", row)
        return bool(row)

    def remove(self, name: str) -> bool:
        with self._lock, self._db:
            return self._remove(name)

    def all(self) -> list[dict]:
        with self._lock:
            rows = self._db.execute("SELECT name, private FROM doc ORDER BY name").fetchall()
        return [{"name": n, "private": bool(p)} for n, p in rows]

    def search(self, query: str, limit: int = 4) -> list[dict]:
        words = [w for w in re.split(r"[^\w\u0900-\u0dff]+", query) if len(w) > 1][:30]
        if not words:
            return []
        match = " OR ".join(f'"{w}"' for w in words)
        with self._lock:
            rows = self._db.execute(
                "SELECT doc.name, doc.private, chunk.line, chunk.text FROM chunk "
                "JOIN doc ON doc.id = chunk.doc WHERE chunk MATCH ? ORDER BY bm25(chunk) LIMIT ?",
                (match, limit),
            ).fetchall()
        return [{"name": n, "private": bool(p), "line": ln, "text": t} for n, p, ln, t in rows]

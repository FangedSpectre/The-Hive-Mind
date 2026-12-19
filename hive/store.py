"""SQLite-backed persistence for runs and the autonomous task queue.

The runtime is stateless by design. This module gives it memory: every run,
finding, and trace event is written to disk, and work can be queued up for the
scheduler to pick up later.

SQLite is used deliberately. It ships with Python, needs no server, survives
crashes, and is honest about concurrency with a single writer lock.
"""

from __future__ import annotations

import json
import sqlite3
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from .runtime import RunResult

SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS runs (
    id          TEXT PRIMARY KEY,
    task        TEXT NOT NULL,
    answer      TEXT NOT NULL,
    duration_ms REAL NOT NULL,
    created_at  REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS findings (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id     TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    step       TEXT NOT NULL,
    tool       TEXT NOT NULL,
    value_json TEXT,
    error      TEXT,
    confidence REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS events (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id       TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    event        TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at   REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS queue (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    task        TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'pending',
    priority    INTEGER NOT NULL DEFAULT 0,
    attempts    INTEGER NOT NULL DEFAULT 0,
    last_error  TEXT,
    run_id      TEXT,
    created_at  REAL NOT NULL,
    started_at  REAL,
    finished_at REAL
);

CREATE INDEX IF NOT EXISTS idx_queue_status ON queue(status, priority DESC, id);
CREATE INDEX IF NOT EXISTS idx_runs_created ON runs(created_at DESC);
"""


@dataclass(frozen=True)
class Job:
    """A queued unit of work."""

    id: int
    task: str
    status: str
    priority: int
    attempts: int
    last_error: str | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "task": self.task,
            "status": self.status,
            "priority": self.priority,
            "attempts": self.attempts,
            "last_error": self.last_error,
        }


def _dump(value: Any) -> str | None:
    if value is None:
        return None
    try:
        return json.dumps(value, default=str)
    except TypeError:
        return json.dumps(str(value))


class RunStore:
    """Durable store for run history and the task queue."""

    def __init__(self, path: str | Path = "hive.db") -> None:
        self.path = str(path)
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "RunStore":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    # -- runs ---------------------------------------------------------------

    def save_run(self, result: RunResult, *, run_id: str | None = None) -> str:
        """Persist a completed run with its findings and trace."""
        identifier = run_id or uuid.uuid4().hex
        now = time.time()
        with self._conn:
            self._conn.execute(
                "INSERT INTO runs (id, task, answer, duration_ms, created_at) VALUES (?, ?, ?, ?, ?)",
                (identifier, result.task, result.answer, result.duration_ms, now),
            )
            self._conn.executemany(
                """INSERT INTO findings (run_id, step, tool, value_json, error, confidence)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                [
                    (identifier, f.step, f.tool, _dump(f.value), f.error, f.confidence)
                    for f in result.findings
                ],
            )
            self._conn.executemany(
                "INSERT INTO events (run_id, event, payload_json, created_at) VALUES (?, ?, ?, ?)",
                [(identifier, r.get("event", "?"), _dump(r), now) for r in result.trace],
            )
        return identifier

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        row = self._conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        if row is None:
            return None

        findings = [
            {
                "step": f["step"],
                "tool": f["tool"],
                "value": json.loads(f["value_json"]) if f["value_json"] else None,
                "error": f["error"],
                "confidence": f["confidence"],
            }
            for f in self._conn.execute(
                "SELECT * FROM findings WHERE run_id = ? ORDER BY id", (run_id,)
            )
        ]
        events = [
            json.loads(e["payload_json"])
            for e in self._conn.execute(
                "SELECT * FROM events WHERE run_id = ? ORDER BY id", (run_id,)
            )
        ]
        return {
            "id": row["id"],
            "task": row["task"],
            "answer": row["answer"],
            "duration_ms": row["duration_ms"],
            "created_at": row["created_at"],
            "findings": findings,
            "trace": events,
        }

    def list_runs(self, limit: int = 20) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT id, task, answer, duration_ms, created_at FROM runs ORDER BY created_at DESC LIMIT ?",
            (limit,),
        )
        return [dict(row) for row in rows]

    def count_runs(self) -> int:
        return int(self._conn.execute("SELECT COUNT(*) FROM runs").fetchone()[0])

    # -- queue --------------------------------------------------------------

    def enqueue(self, task: str, *, priority: int = 0) -> int:
        if not task or not task.strip():
            raise ValueError("queued task must not be empty")
        with self._conn:
            cursor = self._conn.execute(
                "INSERT INTO queue (task, priority, created_at) VALUES (?, ?, ?)",
                (task, priority, time.time()),
            )
        return int(cursor.lastrowid)

    def claim_next(self) -> Job | None:
        """Atomically take the highest-priority pending job."""
        with self._conn:
            row = self._conn.execute(
                "SELECT * FROM queue WHERE status = 'pending' "
                "ORDER BY priority DESC, id ASC LIMIT 1"
            ).fetchone()
            if row is None:
                return None
            self._conn.execute(
                "UPDATE queue SET status = 'running', started_at = ?, attempts = attempts + 1 WHERE id = ?",
                (time.time(), row["id"]),
            )
        return Job(
            id=row["id"],
            task=row["task"],
            status="running",
            priority=row["priority"],
            attempts=row["attempts"] + 1,
            last_error=row["last_error"],
        )

    def complete(self, job_id: int, run_id: str) -> None:
        with self._conn:
            self._conn.execute(
                "UPDATE queue SET status = 'done', run_id = ?, finished_at = ? WHERE id = ?",
                (run_id, time.time(), job_id),
            )

    def fail(self, job_id: int, error: str, *, retry: bool = False) -> None:
        status = "pending" if retry else "failed"
        with self._conn:
            self._conn.execute(
                "UPDATE queue SET status = ?, last_error = ?, finished_at = ? WHERE id = ?",
                (status, error, None if retry else time.time(), job_id),
            )

    def requeue_stale(self) -> int:
        """Return jobs interrupted mid-run to the queue. Returns how many."""
        with self._conn:
            cursor = self._conn.execute(
                "UPDATE queue SET status = 'pending' WHERE status = 'running'"
            )
        return int(cursor.rowcount or 0)

    def queue_stats(self) -> dict[str, int]:
        counts = {row["status"]: row["n"] for row in self._conn.execute(
            "SELECT status, COUNT(*) AS n FROM queue GROUP BY status"
        )}
        return {
            "pending": counts.get("pending", 0),
            "running": counts.get("running", 0),
            "done": counts.get("done", 0),
            "failed": counts.get("failed", 0),
        }

    def list_jobs(self, status: str | None = None, limit: int = 50) -> Iterable[dict[str, Any]]:
        if status is None:
            rows = self._conn.execute(
                "SELECT * FROM queue ORDER BY id DESC LIMIT ?", (limit,)
            )
        else:
            rows = self._conn.execute(
                "SELECT * FROM queue WHERE status = ? ORDER BY id DESC LIMIT ?", (status, limit)
            )
        return [dict(row) for row in rows]

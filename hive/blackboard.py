"""Thread-safe shared memory used by every agent in the hive.

The blackboard is the only channel agents use to communicate. Agents never
call each other directly, which keeps the runtime easy to trace and test.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable


@dataclass(frozen=True)
class Entry:
    """A single immutable fact posted to the blackboard."""

    key: str
    value: Any
    author: str
    tags: tuple[str, ...] = ()
    confidence: float = 1.0
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "value": self.value,
            "author": self.author,
            "tags": list(self.tags),
            "confidence": self.confidence,
            "created_at": self.created_at,
        }


class Blackboard:
    """Append-only shared memory with tag queries and change notifications."""

    def __init__(self) -> None:
        self._entries: list[Entry] = []
        self._lock = threading.RLock()
        self._subscribers: list[Callable[[Entry], None]] = []

    def post(
        self,
        key: str,
        value: Any,
        *,
        author: str,
        tags: Iterable[str] = (),
        confidence: float = 1.0,
    ) -> Entry:
        """Publish a fact and notify subscribers."""
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("confidence must be between 0.0 and 1.0")

        entry = Entry(
            key=key,
            value=value,
            author=author,
            tags=tuple(tags),
            confidence=confidence,
        )
        with self._lock:
            self._entries.append(entry)
            subscribers = list(self._subscribers)

        for callback in subscribers:
            callback(entry)
        return entry

    def subscribe(self, callback: Callable[[Entry], None]) -> Callable[[], None]:
        """Register a callback. Returns a function that unsubscribes it."""
        with self._lock:
            self._subscribers.append(callback)

        def unsubscribe() -> None:
            with self._lock:
                if callback in self._subscribers:
                    self._subscribers.remove(callback)

        return unsubscribe

    def all(self) -> list[Entry]:
        with self._lock:
            return list(self._entries)

    def by_tag(self, tag: str) -> list[Entry]:
        with self._lock:
            return [entry for entry in self._entries if tag in entry.tags]

    def latest(self, tag: str) -> Entry | None:
        matches = self.by_tag(tag)
        return matches[-1] if matches else None

    def __len__(self) -> int:
        with self._lock:
            return len(self._entries)

    def to_dict(self) -> list[dict[str, Any]]:
        return [entry.to_dict() for entry in self.all()]

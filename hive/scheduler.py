"""An autonomous scheduler that drains a task queue and records every run.

The loop is deliberately boring: claim a job, run it, persist the result, repeat.
Idle time backs off so an empty queue does not spin a CPU, and a failed run is
retried a bounded number of times before being parked as failed.

Sleep and clock are injected so the whole loop can be tested without waiting.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Callable

from .runtime import HiveRuntime
from .store import RunStore


@dataclass(frozen=True)
class SchedulerConfig:
    """Knobs for the autonomous loop."""

    interval: float = 5.0
    idle_backoff: float = 2.0
    max_idle_backoff: float = 60.0
    max_attempts: int = 3
    max_jobs: int | None = None


class Scheduler:
    """Background worker that executes queued tasks through the hive runtime."""

    def __init__(
        self,
        store: RunStore,
        runtime: HiveRuntime | None = None,
        config: SchedulerConfig | None = None,
        *,
        sleep: Callable[[float], None] = time.sleep,
        log: Callable[[str], None] | None = None,
        should_stop: Callable[[], bool] | None = None,
    ) -> None:
        self.store = store
        self.runtime = runtime or HiveRuntime()
        self.config = config or SchedulerConfig()
        self._sleep = sleep
        self._log = log or (lambda message: None)
        self._should_stop = should_stop or (lambda: False)
        self.processed = 0

    def run_once(self) -> dict[str, Any] | None:
        """Claim and execute a single job. Returns None when the queue is empty."""
        job = self.store.claim_next()
        if job is None:
            return None

        self._log(f"claimed job {job.id}: {job.task}")
        try:
            result = self.runtime.run(job.task)
        except Exception as exc:  # a bad task must not kill the loop
            retry = job.attempts < self.config.max_attempts
            self.store.fail(job.id, f"{type(exc).__name__}: {exc}", retry=retry)
            self._log(f"job {job.id} failed ({exc!r}), retry={retry}")
            return {"job": job.to_dict(), "error": str(exc), "retried": retry}

        run_id = self.store.save_run(result)
        self.store.complete(job.id, run_id)
        self.processed += 1
        self._log(f"job {job.id} done as run {run_id}")
        return {
            "job": job.to_dict(),
            "run_id": run_id,
            "answer": result.answer,
            "duration_ms": result.duration_ms,
        }

    def run_forever(self, max_jobs: int | None = None) -> int:
        """Drain the queue until empty, stop is requested, or the cap is hit."""
        limit = max_jobs if max_jobs is not None else self.config.max_jobs
        backoff = self.config.idle_backoff
        completed = 0

        self._log(f"scheduler started (interval={self.config.interval}s)")
        while not self._should_stop():
            if limit is not None and completed >= limit:
                self._log(f"reached job cap ({limit})")
                break

            outcome = self.run_once()
            if outcome is None:
                self._log(f"queue empty, sleeping {backoff:.1f}s")
                self._sleep(backoff)
                backoff = min(backoff * 2, self.config.max_idle_backoff)
                continue

            backoff = self.config.idle_backoff
            if "run_id" in outcome:
                completed += 1
            if self.config.interval:
                self._sleep(self.config.interval)

        self._log(f"scheduler stopped after {completed} completed job(s)")
        return completed

import os
import tempfile
import unittest

from hive.runtime import HiveRuntime
from hive.scheduler import Scheduler, SchedulerConfig
from hive.store import RunStore


class ExplodingRuntime:
    def __init__(self):
        self.calls = 0

    def run(self, task):
        self.calls += 1
        raise RuntimeError("provider unavailable")


class SchedulerTestCase(unittest.TestCase):
    def setUp(self):
        handle, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(handle)
        os.unlink(self.db_path)
        self.store = RunStore(self.db_path)
        self.sleeps = []
        self.logs = []

    def tearDown(self):
        self.store.close()
        for suffix in ("", "-wal", "-shm"):
            path = self.db_path + suffix
            if os.path.exists(path):
                os.unlink(path)

    def make(self, **kwargs):
        config = kwargs.pop("config", SchedulerConfig(interval=0, idle_backoff=1))
        return Scheduler(
            self.store,
            kwargs.pop("runtime", HiveRuntime()),
            config,
            sleep=self.sleeps.append,
            log=self.logs.append,
            **kwargs,
        )


class RunOnceTests(SchedulerTestCase):
    def test_empty_queue_returns_none(self):
        self.assertIsNone(self.make().run_once())

    def test_executes_and_persists(self):
        job_id = self.store.enqueue("compute 12 * (3 + 4)")
        outcome = self.make().run_once()

        self.assertEqual(outcome["job"]["id"], job_id)
        self.assertEqual(self.store.count_runs(), 1)
        self.assertEqual(self.store.queue_stats()["done"], 1)
        self.assertIn("84", outcome["answer"])

    def test_failure_is_retried_while_attempts_remain(self):
        runtime = ExplodingRuntime()
        self.store.enqueue("compute 1 + 1")
        scheduler = self.make(runtime=runtime, config=SchedulerConfig(max_attempts=3))

        outcome = scheduler.run_once()
        self.assertTrue(outcome["retried"])
        self.assertEqual(self.store.queue_stats()["pending"], 1)

    def test_failure_is_parked_after_max_attempts(self):
        runtime = ExplodingRuntime()
        self.store.enqueue("compute 1 + 1")
        scheduler = self.make(runtime=runtime, config=SchedulerConfig(max_attempts=1))

        outcome = scheduler.run_once()
        self.assertFalse(outcome["retried"])
        self.assertEqual(self.store.queue_stats()["failed"], 1)

    def test_failed_job_does_not_stop_the_loop(self):
        runtime = ExplodingRuntime()
        self.store.enqueue("compute 1 + 1")
        self.store.enqueue("compute 2 + 2")
        state = {"stopped": False}

        def should_stop():
            return state["stopped"]

        scheduler = self.make(
            runtime=runtime,
            config=SchedulerConfig(interval=0, idle_backoff=1, max_attempts=1),
            should_stop=should_stop,
        )

        def fake_sleep(_seconds):
            state["stopped"] = True

        scheduler._sleep = fake_sleep
        scheduler.run_forever()
        self.assertEqual(runtime.calls, 2)


class RunForeverTests(SchedulerTestCase):
    def test_drains_queue_then_stops_on_cap(self):
        for index in range(3):
            self.store.enqueue(f"compute {index} + 1")

        scheduler = self.make(config=SchedulerConfig(interval=0, max_jobs=3))
        completed = scheduler.run_forever()

        self.assertEqual(completed, 3)
        self.assertEqual(self.store.count_runs(), 3)
        self.assertEqual(self.store.queue_stats()["done"], 3)

    def test_respects_should_stop(self):
        for index in range(5):
            self.store.enqueue(f"compute {index} + 1")
        state = {"runs": 0}

        def should_stop():
            return state["runs"] >= 2

        scheduler = self.make(config=SchedulerConfig(interval=0), should_stop=should_stop)

        original = scheduler.run_once

        def tracking():
            outcome = original()
            if outcome and "run_id" in outcome:
                state["runs"] += 1
            return outcome

        scheduler.run_once = tracking
        scheduler.run_forever()
        self.assertEqual(state["runs"], 2)
        self.assertEqual(self.store.queue_stats()["pending"], 3)

    def test_zero_job_cap_exits_immediately(self):
        scheduler = self.make(config=SchedulerConfig(interval=0, idle_backoff=1, max_idle_backoff=4))
        scheduler.run_forever(max_jobs=0)
        self.assertEqual(self.sleeps, [])

    def test_idle_backoff_grows_and_caps(self):
        state = {"stopped": False}
        sector = self.make(
            config=SchedulerConfig(interval=0, idle_backoff=1, max_idle_backoff=4),
            should_stop=lambda: state["stopped"],
        )

        def on_sleep(seconds):
            self.sleeps.append(seconds)
            if len(self.sleeps) >= 4:
                state["stopped"] = True

        sector._sleep = on_sleep
        sector.run_forever()
        self.assertEqual(self.sleeps, [1, 2, 4, 4])


if __name__ == "__main__":
    unittest.main()

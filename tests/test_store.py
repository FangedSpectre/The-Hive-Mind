import os
import tempfile
import unittest

from hive.runtime import HiveRuntime
from hive.store import RunStore


class StoreTestCase(unittest.TestCase):
    def setUp(self):
        handle, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(handle)
        os.unlink(self.db_path)
        self.store = RunStore(self.db_path)

    def tearDown(self):
        self.store.close()
        for suffix in ("", "-wal", "-shm"):
            path = self.db_path + suffix
            if os.path.exists(path):
                os.unlink(path)


class RunPersistenceTests(StoreTestCase):
    def test_round_trips_a_run(self):
        result = HiveRuntime().run("compute 12 * (3 + 4)")
        run_id = self.store.save_run(result)

        stored = self.store.get_run(run_id)
        self.assertEqual(stored["task"], result.task)
        self.assertEqual(stored["answer"], result.answer)
        self.assertEqual(stored["findings"][0]["value"], 84)
        self.assertTrue(stored["trace"])
        self.assertEqual(stored["trace"][0]["event"], "run.start")

    def test_round_trips_dict_valued_findings(self):
        result = HiveRuntime().run("count the words in 'one two three'")
        run_id = self.store.save_run(result)

        stored = self.store.get_run(run_id)
        self.assertEqual(stored["findings"][0]["value"]["words"], 3)

    def test_unknown_run_returns_none(self):
        self.assertIsNone(self.store.get_run("does-not-exist"))

    def test_list_runs_newest_first_and_limited(self):
        for index in range(3):
            self.store.save_run(HiveRuntime().run(f"compute {index} + 1"))

        runs = self.store.list_runs(limit=2)
        self.assertEqual(len(runs), 2)
        self.assertEqual(runs[0]["task"], "compute 2 + 1")
        self.assertEqual(self.store.count_runs(), 3)

    def test_data_survives_reopening(self):
        run_id = self.store.save_run(HiveRuntime().run("compute 2 + 2"))
        self.store.close()
        self.store = RunStore(self.db_path)
        self.assertIsNotNone(self.store.get_run(run_id))


class QueueTests(StoreTestCase):
    def test_enqueue_rejects_blank(self):
        with self.assertRaises(ValueError):
            self.store.enqueue("   ")

    def test_priority_ordering(self):
        low = self.store.enqueue("compute 1 + 1", priority=0)
        high = self.store.enqueue("compute 2 + 2", priority=10)
        mid = self.store.enqueue("compute 3 + 3", priority=5)

        claimed = [self.store.claim_next().id for _ in range(3)]
        self.assertEqual(claimed, [high, mid, low])

    def test_claim_marks_running_and_counts_attempts(self):
        job_id = self.store.enqueue("compute 1 + 1")
        job = self.store.claim_next()
        self.assertEqual(job.id, job_id)
        self.assertEqual(job.status, "running")
        self.assertEqual(job.attempts, 1)
        self.assertIsNone(self.store.claim_next())

    def test_complete_records_run_id(self):
        job_id = self.store.enqueue("compute 1 + 1")
        self.store.claim_next()
        self.store.complete(job_id, "run-abc")

        job = self.store.list_jobs(status="done")[0]
        self.assertEqual(job["run_id"], "run-abc")
        self.assertIsNotNone(job["finished_at"])

    def test_fail_with_retry_returns_job_to_queue(self):
        job_id = self.store.enqueue("compute 1 + 1")
        self.store.claim_next()
        self.store.fail(job_id, "boom", retry=True)

        stats = self.store.queue_stats()
        self.assertEqual(stats["pending"], 1)
        self.assertEqual(stats["failed"], 0)

    def test_fail_without_retry_parks_job(self):
        job_id = self.store.enqueue("compute 1 + 1")
        self.store.claim_next()
        self.store.fail(job_id, "boom", retry=False)

        stats = self.store.queue_stats()
        self.assertEqual(stats["pending"], 0)
        self.assertEqual(stats["failed"], 1)
        job = self.store.list_jobs(status="failed")[0]
        self.assertEqual(job["last_error"], "boom")

    def test_requeue_stale_returns_interrupted_jobs(self):
        self.store.enqueue("compute 1 + 1")
        self.store.claim_next()
        self.assertEqual(self.store.requeue_stale(), 1)
        self.assertEqual(self.store.queue_stats()["pending"], 1)

    def test_queue_stats_start_empty(self):
        self.assertEqual(
            self.store.queue_stats(), {"pending": 0, "running": 0, "done": 0, "failed": 0}
        )


if __name__ == "__main__":
    unittest.main()

import threading
import unittest

from hive.blackboard import Blackboard


class BlackboardTests(unittest.TestCase):
    def test_post_and_query_by_tag(self):
        board = Blackboard()
        board.post("a", 1, author="alpha", tags=("numbers",))
        board.post("b", 2, author="beta", tags=("numbers", "other"))

        tagged = board.by_tag("numbers")
        self.assertEqual([entry.key for entry in tagged], ["a", "b"])
        self.assertEqual(len(board), 2)

    def test_latest_returns_most_recent(self):
        board = Blackboard()
        board.post("first", 1, author="alpha", tags=("x",))
        board.post("second", 2, author="alpha", tags=("x",))

        latest = board.latest("x")
        self.assertIsNotNone(latest)
        self.assertEqual(latest.key, "second")

    def test_latest_on_missing_tag_is_none(self):
        self.assertIsNone(Blackboard().latest("nope"))

    def test_rejects_invalid_confidence(self):
        board = Blackboard()
        with self.assertRaises(ValueError):
            board.post("a", 1, author="alpha", confidence=1.5)

    def test_subscribers_receive_entries_and_can_unsubscribe(self):
        board = Blackboard()
        seen = []
        unsubscribe = board.subscribe(seen.append)

        board.post("a", 1, author="alpha")
        unsubscribe()
        board.post("b", 2, author="alpha")

        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0].key, "a")

    def test_concurrent_posts_are_all_recorded(self):
        board = Blackboard()

        def publish(worker_id):
            for index in range(50):
                board.post(f"{worker_id}-{index}", index, author=f"w{worker_id}")

        threads = [threading.Thread(target=publish, args=(i,)) for i in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        self.assertEqual(len(board), 200)


if __name__ == "__main__":
    unittest.main()

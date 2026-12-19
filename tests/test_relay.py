import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from bots.discord_relay import (
    RelayError,
    RelayState,
    build_payload,
    format_message,
    pending_runs,
    post_webhook,
    relay_once,
)
from hive.runtime import HiveRuntime
from hive.store import RunStore


class RelayTestCase(unittest.TestCase):
    def setUp(self):
        handle, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(handle)
        os.unlink(self.db_path)
        self.store = RunStore(self.db_path)
        self.state_path = self.db_path + ".state.json"
        self.posts = []

    def tearDown(self):
        self.store.close()
        for suffix in ("", "-wal", "-shm", ".state.json"):
            path = self.db_path + suffix
            if os.path.exists(path):
                os.unlink(path)

    def record(self, task="compute 2 + 2"):
        return self.store.save_run(HiveRuntime().run(task))

    def capture(self, url, payload):
        self.posts.append((url, payload))
        return 204


class FormatTests(unittest.TestCase):
    def test_message_contains_task_answer_and_id(self):
        run = {
            "id": "abcdef1234567890",
            "task": "compute 2 + 2",
            "answer": "- compute 2 + 2 -> 4",
            "duration_ms": 1.25,
        }
        text = format_message(run)
        self.assertIn("compute 2 + 2", text)
        self.assertIn("abcdef123456", text)
        self.assertIn("1.2ms", text)

    def test_long_answers_are_truncated(self):
        run = {"id": "x", "task": "t", "answer": "a" * 5000, "duration_ms": 0}
        text = format_message(run)
        self.assertLessEqual(len(text), 1800)
        self.assertIn("truncated", text)

    def test_discord_payload_suppresses_mentions(self):
        payload = build_payload({"id": "x", "task": "t", "answer": "a", "duration_ms": 0}, "discord")
        self.assertIn("content", payload)
        self.assertEqual(payload["allowed_mentions"], {"parse": []})

    def test_slack_payload_uses_text(self):
        payload = build_payload({"id": "x", "task": "t", "answer": "a", "duration_ms": 0}, "slack")
        self.assertEqual(set(payload), {"text"})


class StateTests(RelayTestCase):
    def test_state_round_trips(self):
        state = RelayState(cursor=123.5, sent=7)
        state.save(self.state_path)
        loaded = RelayState.load(self.state_path)
        self.assertEqual(loaded.cursor, 123.5)
        self.assertEqual(loaded.sent, 7)

    def test_corrupt_state_falls_back_to_default(self):
        with open(self.state_path, "w", encoding="utf-8") as handle:
            handle.write("not json")
        state = RelayState.load(self.state_path)
        self.assertEqual(state.cursor, 0.0)

    def test_missing_state_falls_back_to_default(self):
        self.assertEqual(RelayState.load(self.db_path + ".nope").cursor, 0.0)


class PendingTests(RelayTestCase):
    def test_returns_runs_after_cursor_oldest_first(self):
        first = self.record("compute 1 + 1")
        second = self.record("compute 2 + 2")
        runs = self.store.list_runs()
        by_id = {run["id"]: run for run in runs}

        state = RelayState(cursor=by_id[first]["created_at"])
        pending = pending_runs(self.store, state)
        self.assertEqual([run["id"] for run in pending], [second])

    def test_empty_when_cursor_is_ahead(self):
        self.record()
        state = RelayState(cursor=9_999_999_999)
        self.assertEqual(pending_runs(self.store, state), [])


class RelayOnceTests(RelayTestCase):
    def test_sends_each_run_once(self):
        self.record("compute 1 + 1")
        self.record("compute 2 + 2")
        state = RelayState()

        delivered = relay_once(
            self.store, state, webhook="https://example.test/hook", poster=self.capture
        )
        self.assertEqual(delivered, 2)
        self.assertEqual(len(self.posts), 2)
        self.assertIn("compute 1 + 1", self.posts[0][1]["content"])

        again = relay_once(
            self.store, state, webhook="https://example.test/hook", poster=self.capture
        )
        self.assertEqual(again, 0)
        self.assertEqual(len(self.posts), 2)

    def test_state_is_persisted_after_send(self):
        self.record()
        state = RelayState()
        relay_once(
            self.store,
            state,
            webhook="https://example.test/hook",
            poster=self.capture,
            state_path=self.state_path,
        )
        self.assertGreater(RelayState.load(self.state_path).cursor, 0)

    def test_http_error_raises(self):
        self.record()

        def failing(url, payload):
            return 500

        with self.assertRaises(RelayError):
            relay_once(
                self.store, RelayState(), webhook="https://example.test/hook", poster=failing
            )


class WebhookTransportTests(unittest.TestCase):
    def setUp(self):
        self.received = []
        sink = self.received

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(length)
                sink.append(
                    {
                        "content_type": self.headers.get("Content-Type"),
                        "body": json.loads(body),
                    }
                )
                self.send_response(204)
                self.end_headers()

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_port}/hook"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def test_posts_json_and_returns_status(self):
        status = post_webhook(self.url, {"content": "hello"})
        self.assertEqual(status, 204)
        self.assertEqual(len(self.received), 1)
        self.assertEqual(self.received[0]["content_type"], "application/json")
        self.assertEqual(self.received[0]["body"], {"content": "hello"})

    def test_unreachable_host_raises_relay_error(self):
        with self.assertRaises(RelayError):
            post_webhook("http://127.0.0.1:1/hook", {"content": "x"}, timeout=1)


if __name__ == "__main__":
    unittest.main()

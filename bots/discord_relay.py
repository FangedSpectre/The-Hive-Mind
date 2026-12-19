"""Relay completed hive runs to a Discord or Slack webhook.

The relay reads the same SQLite database the scheduler writes to, so it can run
on a timer next to an unattended hive and announce results in chat.

    python bots/discord_relay.py --webhook https://discord.com/api/webhooks/... --once
    python bots/discord_relay.py --webhook https://hooks.slack.com/... --format slack

State is a small JSON file holding a cursor timestamp, so a restart does not
re-post history. Nothing here needs a bot token: a webhook URL is enough, which
keeps the credentials surface small.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from hive.store import RunStore

MAX_MESSAGE_CHARS = 1800


class RelayError(RuntimeError):
    """Raised when a webhook call fails."""


def format_message(run: dict[str, Any], *, max_chars: int = MAX_MESSAGE_CHARS) -> str:
    """Render one stored run as chat text."""
    run_id = str(run.get("id", "?"))[:12]
    task = str(run.get("task", "")).strip()
    answer = str(run.get("answer", "")).strip()
    duration = float(run.get("duration_ms", 0.0))

    header = f"**Hive run** `{run_id}` · {duration:.1f}ms"
    body = f"**Task:** {task}\n**Result:**\n{answer}"
    text = f"{header}\n{body}"

    if len(text) > max_chars:
        text = text[: max_chars - 12].rstrip() + "\n…truncated"
    return text


def build_payload(run: dict[str, Any], fmt: str = "discord") -> dict[str, Any]:
    """Build a provider-shaped webhook payload."""
    text = format_message(run)
    if fmt == "slack":
        return {"text": text}
    return {"content": text, "allowed_mentions": {"parse": []}}


def post_webhook(
    url: str,
    payload: dict[str, Any],
    *,
    timeout: float = 10.0,
    opener: Callable[..., Any] | None = None,
) -> int:
    """POST a JSON payload. Returns the HTTP status code."""
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": "hive-relay/0.1"},
    )
    open_fn = opener or urllib.request.urlopen
    try:
        with open_fn(request, timeout=timeout) as response:
            return int(getattr(response, "status", 200))
    except urllib.error.HTTPError as exc:
        raise RelayError(f"webhook returned HTTP {exc.code}") from exc
    except urllib.error.URLError as exc:
        raise RelayError(f"webhook unreachable: {exc.reason}") from exc


@dataclass
class RelayState:
    """Cursor for the last run already announced."""

    cursor: float = 0.0
    sent: int = 0

    @classmethod
    def load(cls, path: str | Path) -> "RelayState":
        try:
            raw = json.loads(Path(path).read_text(encoding="utf-8"))
            return cls(cursor=float(raw.get("cursor", 0.0)), sent=int(raw.get("sent", 0)))
        except (OSError, ValueError, TypeError):
            return cls()

    def save(self, path: str | Path) -> None:
        Path(path).write_text(
            json.dumps({"cursor": self.cursor, "sent": self.sent}), encoding="utf-8"
        )


def pending_runs(store: RunStore, state: RelayState, *, limit: int = 50) -> list[dict[str, Any]]:
    """Runs recorded after the cursor, oldest first."""
    runs = store.list_runs(limit=limit)
    fresh = [run for run in runs if float(run.get("created_at", 0)) > state.cursor]
    fresh.sort(key=lambda run: float(run.get("created_at", 0)))
    return fresh


def relay_once(
    store: RunStore,
    state: RelayState,
    *,
    webhook: str,
    fmt: str = "discord",
    poster: Callable[[str, dict[str, Any]], int] = post_webhook,
    state_path: str | Path | None = None,
) -> int:
    """Send every pending run. Returns how many were delivered."""
    delivered = 0
    for run in pending_runs(store, state):
        status = poster(webhook, build_payload(run, fmt))
        if status >= 300:
            raise RelayError(f"webhook returned HTTP {status}")
        state.cursor = max(state.cursor, float(run.get("created_at", 0)))
        state.sent += 1
        delivered += 1
        if state_path:
            state.save(state_path)
    return delivered


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Relay hive runs to a chat webhook.")
    parser.add_argument("--webhook", required=True, help="Discord or Slack webhook URL")
    parser.add_argument("--db", default="hive.db", help="SQLite database written by the scheduler")
    parser.add_argument("--format", choices=("discord", "slack"), default="discord")
    parser.add_argument("--state", default="relay-state.json", help="cursor file path")
    parser.add_argument("--once", action="store_true", help="send pending runs and exit")
    parser.add_argument("--interval", type=float, default=15.0, help="seconds between polls")
    args = parser.parse_args(argv)

    state = RelayState.load(args.state)
    try:
        with RunStore(args.db) as store:
            if args.once:
                count = relay_once(
                    store, state, webhook=args.webhook, fmt=args.format, state_path=args.state
                )
                print(f"relayed {count} run(s)")
                return 0

            print(f"relay watching {args.db} every {args.interval}s", file=sys.stderr)
            while True:
                count = relay_once(
                    store, state, webhook=args.webhook, fmt=args.format, state_path=args.state
                )
                if count:
                    print(f"relayed {count} run(s)", file=sys.stderr)
                time.sleep(args.interval)
    except RelayError as exc:
        print(f"relay failed: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

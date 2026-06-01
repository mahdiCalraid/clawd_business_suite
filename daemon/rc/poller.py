from __future__ import annotations

import logging
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Optional

import requests

from .client import RocketChatClient

log = logging.getLogger("showcase.poller")


class ChannelPoller:
    def __init__(self, client: RocketChatClient, room_id: str, endpoint_prefix: str = "groups", poll_interval: int = 5, own_username: str = ""):
        self.client = client
        self.room_id = room_id
        self.endpoint_prefix = endpoint_prefix
        self.poll_interval = poll_interval
        self.own_username = own_username
        self._last_ts: Optional[str] = None

    def anchor_to_latest(self) -> None:
        """Replay recent unhandled messages without reprocessing old history."""
        messages = self.client.get_history(self.room_id, count=50, endpoint_prefix=self.endpoint_prefix)
        if not messages:
            log.info("Channel %s appears empty, starting from beginning.", self.room_id)
            return
        for message in messages:
            if message.get("u", {}).get("username", "") == self.own_username:
                self._last_ts = message.get("ts", "")
                log.info("Anchored room %s to last bot message ts=%s", self.room_id, self._last_ts)
                return
        self._last_ts = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat()
        log.info(
            "No bot message found in room %s history. Anchoring to %s to catch recent requests.",
            self.room_id,
            self._last_ts,
        )

    def fetch_new_messages(self, count: int = 20) -> List[Dict[str, Any]]:
        messages = self.client.get_history(self.room_id, count=count, endpoint_prefix=self.endpoint_prefix)
        new_messages: List[Dict[str, Any]] = []
        for message in reversed(messages):
            ts = message.get("ts", "")
            user = message.get("u", {}).get("username", "")
            if self._last_ts and ts <= self._last_ts:
                continue
            self._last_ts = ts
            if user == self.own_username:
                continue
            new_messages.append(message)
        return new_messages

    def poll_loop(self, on_message: Callable[[Dict[str, Any]], None]) -> None:
        self.anchor_to_latest()
        while True:
            try:
                for message in self.fetch_new_messages():
                    user = message.get("u", {}).get("username", "?")
                    text = str(message.get("msg") or "")
                    log.info("New message from %s in %s: %s", user, self.room_id, text[:80])
                    on_message(message)
            except requests.RequestException as exc:
                log.warning("Rocket.Chat poll failed: %s", exc)
            except Exception:
                log.exception("Unexpected poll-loop failure")
            time.sleep(self.poll_interval)

from __future__ import annotations

import logging
import time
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
        while True:
            try:
                for message in self.fetch_new_messages():
                    on_message(message)
            except requests.RequestException as exc:
                log.warning("Rocket.Chat poll failed: %s", exc)
            except Exception:
                log.exception("Unexpected poll-loop failure")
            time.sleep(self.poll_interval)

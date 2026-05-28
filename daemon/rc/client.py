"""Thin Rocket.Chat client wrapper retained for the public showcase."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Tuple

import requests

from .credentials import load_credentials


class RocketChatClient:
    def __init__(self, url: str = "", username: str = "", password: str = ""):
        credentials = load_credentials()
        self.url = url or credentials.get("url") or "http://localhost:65191"
        self._username = username or credentials.get("username", "")
        self._password = password or credentials.get("password", "")
        self._authenticated_username = ""
        self._headers: Dict[str, str] = {}
        self._logged_in = False

    def login(self) -> Dict[str, str]:
        if not self._username or not self._password:
            raise ValueError("Rocket.Chat credentials are missing. Run `python daemon/main.py --configure-rc` or set ACLI_RC_URL, ACLI_RC_USER, and ACLI_RC_PASS.")
        response = requests.post(
            f"{self.url}/api/v1/login",
            data={"user": self._username, "password": self._password},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()["data"]
        self._authenticated_username = str(data.get("me", {}).get("username") or self._username)
        self._headers = {
            "X-Auth-Token": data["authToken"],
            "X-User-Id": data["userId"],
            "Content-Type": "application/json",
        }
        self._logged_in = True
        return self._headers

    @property
    def username(self) -> str:
        return self._authenticated_username or self._username

    def _require_auth(self) -> None:
        if not self._logged_in:
            raise RuntimeError("Call login() first.")

    def resolve_room_id(self, room_name: str) -> Tuple[str, str]:
        self._require_auth()
        for endpoint, key in (("groups.info", "group"), ("channels.info", "channel")):
            response = requests.get(
                f"{self.url}/api/v1/{endpoint}",
                headers=self._headers,
                params={"roomName": room_name},
                timeout=10,
            )
            if response.status_code == 200:
                room = response.json().get(key, {})
                if room.get("_id"):
                    return room["_id"], endpoint.split(".")[0]
        return "", ""

    def get_history(self, room_id: str, count: int = 20, endpoint_prefix: str = "groups") -> List[Dict[str, Any]]:
        self._require_auth()
        response = requests.get(
            f"{self.url}/api/v1/{endpoint_prefix}.history",
            headers=self._headers,
            params={"roomId": room_id, "count": count},
            timeout=15,
        )
        if response.status_code == 200 and response.json().get("success"):
            return response.json().get("messages", [])
        return []

    def post_message(self, room_id: str, text: str) -> Dict[str, Any]:
        self._require_auth()
        response = requests.post(
            f"{self.url}/api/v1/chat.postMessage",
            headers=self._headers,
            json={"roomId": room_id, "text": text},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

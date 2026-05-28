from __future__ import annotations

from typing import Optional

from .matter import MatterState


class MatterResolver:
    def __init__(self) -> None:
        self._room_map: dict[str, str] = {}
        self._name_map: dict[str, str] = {}

    def register(self, matter_dir: str) -> None:
        data = MatterState(matter_dir).load_matter()
        channel = data.get("channel", {})
        room_id = str(channel.get("room_id") or "")
        channel_name = str(channel.get("name") or "")
        if room_id:
            self._room_map[room_id] = matter_dir
        if channel_name:
            self._name_map[channel_name] = matter_dir

    def resolve(self, room_id: str = "", channel_name: str = "") -> Optional[str]:
        if room_id and room_id in self._room_map:
            return self._room_map[room_id]
        if channel_name and channel_name in self._name_map:
            return self._name_map[channel_name]
        return None


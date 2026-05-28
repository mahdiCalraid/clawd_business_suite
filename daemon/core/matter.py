from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from .models import DEFAULT_AGENT_IDS, DEFAULT_AGENT_MODEL_CONFIG, ensure_sessions_models, ensure_settings_models


class MatterState:
    """Manages the public showcase matter contract."""

    def __init__(self, matter_dir: str):
        self.matter_dir = Path(matter_dir)
        self.acli_state_dir = self.matter_dir / "acli"
        self.matter_file = self.acli_state_dir / "matter.json"
        self.sessions_file = self.acli_state_dir / "sessions.json"
        self.settings_file = self.acli_state_dir / "acli_settings.json"
        self.routing_log = self.acli_state_dir / "routing_log.jsonl"

    def initialize(
        self,
        matter_id: str,
        channel_name: str,
        room_id: str = "",
        default_agent: str = "mock",
        default_responder: str = "",
        workflow_name: str = "",
    ) -> None:
        self.acli_state_dir.mkdir(parents=True, exist_ok=True)
        if not self.matter_file.exists():
            self.save_matter(
                {
                    "matter_id": matter_id,
                    "workflow_name": workflow_name,
                    "workspace": ".",
                    "channel": {"name": channel_name, "room_id": room_id},
                    "default_agent": default_agent,
                    "default_responder": default_responder or default_agent,
                    "active_agents": list(DEFAULT_AGENT_IDS),
                    "allowed_read_dirs": ["."],
                    "allowed_write_dirs": ["."],
                    "local_conventions": {},
                }
            )
        elif workflow_name:
            matter = self.load_matter()
            if not matter.get("workflow_name"):
                matter["workflow_name"] = workflow_name
            if not matter.get("default_responder"):
                matter["default_responder"] = str(matter.get("default_agent") or default_agent)
            self.save_matter(matter)
        if not self.settings_file.exists():
            self.save_settings(
                {
                    "conversation_context_messages": 12,
                    "agent_models": DEFAULT_AGENT_MODEL_CONFIG,
                }
            )
        if not self.sessions_file.exists():
            sessions = {
                "matter_id": matter_id,
                "workspace": ".",
                "channel": {"name": channel_name, "room_id": room_id},
                "agents": {},
            }
            sessions, _ = ensure_sessions_models(sessions)
            self.save_sessions(sessions)
        if not self.routing_log.exists():
            self.routing_log.touch()

    def load_matter(self) -> Dict[str, Any]:
        with open(self.matter_file, "r", encoding="utf-8") as handle:
            return json.load(handle)

    def save_matter(self, matter_data: Dict[str, Any]) -> None:
        with open(self.matter_file, "w", encoding="utf-8") as handle:
            json.dump(matter_data, handle, indent=2)
            handle.write("\n")

    def load_settings(self) -> Dict[str, Any]:
        with open(self.settings_file, "r", encoding="utf-8") as handle:
            settings = json.load(handle)
        settings, changed = ensure_settings_models(settings)
        if changed:
            self.save_settings(settings)
        return settings

    def save_settings(self, settings_data: Dict[str, Any]) -> None:
        with open(self.settings_file, "w", encoding="utf-8") as handle:
            json.dump(settings_data, handle, indent=2)
            handle.write("\n")

    def load_sessions(self) -> Dict[str, Any]:
        with open(self.sessions_file, "r", encoding="utf-8") as handle:
            sessions = json.load(handle)
        sessions, changed = ensure_sessions_models(sessions)
        if changed:
            self.save_sessions(sessions)
        return sessions

    def save_sessions(self, sessions_data: Dict[str, Any]) -> None:
        with open(self.sessions_file, "w", encoding="utf-8") as handle:
            json.dump(sessions_data, handle, indent=2)
            handle.write("\n")

    def append_routing_event(self, event: Dict[str, Any]) -> None:
        with open(self.routing_log, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(event) + "\n")

"""Public model catalog with exact-match lookup only."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, Optional

DEFAULT_AGENT_MODEL_CONFIG: Dict[str, Dict[str, Any]] = {
    "mock": {
        "default_model": "showcase-v1",
        "available_models": ["showcase-v1"],
        "aliases": {"default": "showcase-v1"},
    },
    "agy": {
        "default_model": "",
        "available_models": [],
        "aliases": {},
    },
    "codex": {
        "default_model": "gpt-5.4",
        "available_models": ["gpt-5.4", "gpt-5.5", "gpt-5.4-mini"],
        "aliases": {"5.4": "gpt-5.4", "5.5": "gpt-5.5", "mini": "gpt-5.4-mini"},
    },
    "claude": {
        "default_model": "claude-sonnet-4-6",
        "available_models": ["claude-sonnet-4-6", "claude-opus-4-7", "claude-haiku-3-5"],
        "aliases": {"sonnet": "claude-sonnet-4-6", "opus": "claude-opus-4-7", "haiku": "claude-haiku-3-5"},
    },
    "gemini": {
        "default_model": "gemini-2.5-pro",
        "available_models": ["gemini-2.5-pro", "gemini-2.5-flash"],
        "aliases": {"pro": "gemini-2.5-pro", "flash": "gemini-2.5-flash"},
    },
}

DEFAULT_AGENT_IDS = ("mock", "agy", "codex", "claude", "gemini")


def ensure_settings_models(settings_data: Dict[str, Any]) -> tuple[Dict[str, Any], bool]:
    settings = deepcopy(settings_data or {})
    changed = False
    if not isinstance(settings.get("agent_models"), dict):
        settings["agent_models"] = deepcopy(DEFAULT_AGENT_MODEL_CONFIG)
        changed = True
    return settings, changed


def ensure_sessions_models(sessions_data: Dict[str, Any]) -> tuple[Dict[str, Any], bool]:
    sessions = deepcopy(sessions_data or {})
    changed = False
    agents = sessions.setdefault("agents", {})
    for agent_id in DEFAULT_AGENT_IDS:
        if agent_id not in agents:
            agents[agent_id] = {
                "tool": agent_id,
                "rc_username": agent_id,
                "active_session_id": "",
                "current_model": "",
                "status": "idle",
                "last_routed_at": None,
            }
            changed = True
    return sessions, changed


def get_default_model(agent_id: str, settings_data: Optional[Dict[str, Any]] = None) -> str:
    config = (settings_data or {}).get("agent_models") or DEFAULT_AGENT_MODEL_CONFIG
    return str(config.get(agent_id, {}).get("default_model") or "")


def resolve_model_request(agent_id: str, requested_model: Optional[str], settings_data: Optional[Dict[str, Any]] = None) -> Optional[str]:
    if not requested_model:
        return get_default_model(agent_id, settings_data)
    config = (settings_data or {}).get("agent_models") or DEFAULT_AGENT_MODEL_CONFIG
    agent_config = config.get(agent_id, {})
    available = set(agent_config.get("available_models") or [])
    aliases = agent_config.get("aliases") or {}
    requested = requested_model.strip()
    if requested in available:
        return requested
    return aliases.get(requested.lower())


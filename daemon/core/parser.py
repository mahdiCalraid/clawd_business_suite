"""Simplified message parser for the public showcase."""

from __future__ import annotations

import re
from typing import Dict, Optional, Tuple

AGENT_ALIASES: Dict[str, str] = {
    "mock": "mock",
    "agy": "agy",
    "antigravity": "agy",
    "codex": "codex",
    "claude": "claude",
    "gemini": "gemini",
}

_MENTION_RE = re.compile(
    r"@(" + "|".join(re.escape(name) for name in AGENT_ALIASES) + r")\b",
    re.IGNORECASE,
)


def detect_agent_mention(text: str) -> Optional[str]:
    matches = _MENTION_RE.findall(text or "")
    if len(matches) != 1:
        return None
    return AGENT_ALIASES[matches[0].lower()]


def parse_message(text: str) -> Tuple[Optional[str], str]:
    agent = detect_agent_mention(text)
    if not agent:
        return None, (text or "").strip()
    instruction = _MENTION_RE.sub("", text or "").strip()
    return agent, instruction

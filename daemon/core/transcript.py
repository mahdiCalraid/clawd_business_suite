from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List


@dataclass
class NormalizedEvent:
    timestamp: str
    agent_id: str
    session_id: str
    event_type: str
    role: str = "agent"
    text: str = ""
    summary: str = ""
    command: str = ""
    files_changed: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


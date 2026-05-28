from __future__ import annotations

import threading
from datetime import datetime, timezone
from typing import Any, Dict, Optional


class RunRegistry:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._runs: Dict[str, Dict[str, Dict[str, Any]]] = {}

    def register_run(self, matter_dir: str, agent: str, run_data: Dict[str, Any]) -> None:
        with self._lock:
            self._runs.setdefault(matter_dir, {})
            run_data["start_time"] = datetime.now(timezone.utc).isoformat()
            self._runs[matter_dir][agent] = run_data

    def get_run(self, matter_dir: str, agent: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            return self._runs.get(matter_dir, {}).get(agent)


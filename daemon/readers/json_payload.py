from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


def load_payload(matter_dir: str) -> Dict[str, Any]:
    payload_path = Path(matter_dir) / "input.json"
    if not payload_path.exists():
        return {}
    return json.loads(payload_path.read_text(encoding="utf-8"))

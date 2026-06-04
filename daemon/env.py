"""Minimal .env loader for local showcase runs."""

from __future__ import annotations

import os
from pathlib import Path


def load_repo_env(project_root: Path) -> bool:
    env_path = project_root / ".env"
    if not env_path.exists():
        return False

    loaded = False
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if not key or key.startswith("#"):
            continue
        value = value.strip()
        if value and len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        if key not in os.environ or key.startswith("ACLI_RC_") or key in ("ROOT_URL", "RC_ADMIN_USER", "RC_ADMIN_PASS", "RC_ADMIN_EMAIL"):
            os.environ[key] = value
        loaded = True
    return loaded

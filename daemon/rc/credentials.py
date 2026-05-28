"""Local Rocket.Chat credential helpers for the public showcase."""

from __future__ import annotations

import json
import os
from getpass import getpass
from pathlib import Path
from typing import Dict


def credentials_path() -> Path:
    override = os.environ.get("ACLI_RC_CREDENTIALS_FILE", "").strip()
    if override:
        return Path(override).expanduser()
    return Path.home() / ".config" / "clawd_business_suite" / "rocket_chat_credentials.json"


def load_credentials() -> Dict[str, str]:
    creds = {
        "url": os.environ.get("ACLI_RC_URL", "").strip(),
        "username": os.environ.get("ACLI_RC_USER", "").strip(),
        "password": os.environ.get("ACLI_RC_PASS", "").strip(),
    }
    if all(creds.values()):
        return creds
    path = credentials_path()
    if not path.exists():
        return creds
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in creds:
        if not creds[key]:
            creds[key] = str(data.get(key, "")).strip()
    return creds


def save_credentials(*, url: str, username: str, password: str) -> Path:
    path = credentials_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"url": url.strip(), "username": username.strip(), "password": password}
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:
        pass
    return path


def prompt_and_save_credentials() -> Path:
    existing = load_credentials()
    url = input(f"Rocket.Chat URL [{existing.get('url') or 'http://localhost:65191'}]: ").strip() or existing.get("url") or "http://localhost:65191"
    username = input(f"Bot username [{existing.get('username') or 'demo-bot'}]: ").strip() or existing.get("username") or "demo-bot"
    password = getpass("Bot password: ").strip() or existing.get("password", "")
    if not password:
        raise ValueError("A Rocket.Chat password is required.")
    return save_credentials(url=url, username=username, password=password)


def delete_credentials() -> bool:
    path = credentials_path()
    if path.exists():
        path.unlink()
        return True
    return False

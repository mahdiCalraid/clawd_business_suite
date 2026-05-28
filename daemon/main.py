from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from pathlib import Path
from typing import Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from daemon.adapters.agy import AgyAdapter
from daemon.adapters.mock import MockAdapter
from daemon.core.matter import MatterState
from daemon.core.models import DEFAULT_AGENT_IDS
from daemon.core.orchestrator import Orchestrator
from daemon.core.resolver import MatterResolver
from daemon.rc.client import RocketChatClient
from daemon.rc.credentials import credentials_path, delete_credentials, prompt_and_save_credentials
from daemon.rc.poller import ChannelPoller

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("showcase.main")


def _project_root() -> Path:
    return PROJECT_ROOT


def _build_adapters() -> dict:
    adapters: dict = {agent_id: MockAdapter() for agent_id in DEFAULT_AGENT_IDS}
    adapters["agy"] = AgyAdapter()
    return adapters


def _load_registry(registry_path: Path) -> list[dict]:
    data = json.loads(registry_path.read_text(encoding="utf-8"))
    matters = data.get("matters", [])
    if not isinstance(matters, list):
        raise ValueError("matters registry must be a list")
    return matters


def _ensure_matters(entries: Iterable[dict], root: Path) -> list[dict]:
    resolved = []
    for entry in entries:
        rel_path = entry["path"]
        matter_path = (root / rel_path).resolve()
        state = MatterState(str(matter_path))
        state.initialize(
            matter_id=entry["matter_id"],
            channel_name=entry["channel_name"],
            default_agent=entry.get("default_agent", "mock"),
            default_responder=entry.get("default_responder", entry.get("default_agent", "mock")),
            workflow_name=entry.get("workflow_name", ""),
        )
        resolved.append({**entry, "abs_path": str(matter_path)})
    return resolved


def _load_runtime(registry_path: Path) -> tuple[list[dict], MatterResolver]:
    root = _project_root()
    entries = _ensure_matters(_load_registry(registry_path), root)
    resolver = MatterResolver()
    for entry in entries:
        resolver.register(entry["abs_path"])
    return entries, resolver


def run_demo(registry_path: Path, demo_name: str | None = None) -> int:
    entries, _resolver = _load_runtime(registry_path)
    orchestrator = Orchestrator(adapters=_build_adapters())

    selected = [entry for entry in entries if demo_name in (None, entry["workflow_name"])]
    if not selected:
        raise SystemExit(f"No demo found for {demo_name!r}")

    for entry in selected:
        result = orchestrator.run_demo(
            entry["abs_path"],
            workflow_name=entry["workflow_name"],
            instruction=entry["instruction"],
            agent_id=entry.get("default_agent", os.environ.get("ACLI_DEFAULT_AGENT", "mock")),
        )
        log.info("Rendered %s -> %s", entry["workflow_name"], result["output_path"])
    return 0


def run_room_listener(registry_path: Path, room_name: str, *, listen_once: bool, poll_interval: int) -> int:
    entries, resolver = _load_runtime(registry_path)
    known_rooms = {entry["channel_name"] for entry in entries}
    if room_name not in known_rooms:
        raise SystemExit(f"Unknown room {room_name!r}. Expected one of: {', '.join(sorted(known_rooms))}")

    client = RocketChatClient()
    client.login()
    own_username = client.username
    if not own_username:
        raise SystemExit("Rocket.Chat login succeeded but did not resolve a bot username.")
    room_id, endpoint_prefix = client.resolve_room_id(room_name)
    if not room_id:
        raise SystemExit(f"Could not resolve Rocket.Chat room {room_name!r}.")

    matter_dir = resolver.resolve(room_id=room_id, channel_name=room_name)
    if not matter_dir:
        raise SystemExit(f"No matter mapping found for room {room_name!r}.")

    orchestrator = Orchestrator(adapters=_build_adapters())
    poller = ChannelPoller(
        client,
        room_id,
        endpoint_prefix=endpoint_prefix,
        poll_interval=poll_interval,
        own_username=own_username,
    )

    def on_message(message: dict) -> None:
        result = orchestrator.handle_message(
            matter_dir,
            message_text=str(message.get("msg") or ""),
            username=str(message.get("u", {}).get("username") or ""),
            room_id=room_id,
            channel_name=room_name,
        )
        response_text = result.get("response_text", "")
        if response_text:
            client.post_message(room_id, response_text)
            log.info("Responded to %s in %s", message.get("_id", "message"), room_name)

    if listen_once:
        for message in poller.fetch_new_messages():
            on_message(message)
        return 0

    log.info("Listening to room %s with %ss poll interval", room_name, poll_interval)
    poller.poll_loop(on_message)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the public showcase daemon demos.")
    parser.add_argument("--registry", default=os.environ.get("ACLI_MATTERS_FILE", "examples/matters.example.json"))
    parser.add_argument("--demo", default=None, help="Run a single named workflow.")
    parser.add_argument("--demo-all", action="store_true", help="Run all demo workflows.")
    parser.add_argument("--configure-rc", action="store_true", help="Prompt for Rocket.Chat credentials and save them locally.")
    parser.add_argument("--clear-rc-credentials", action="store_true", help="Delete locally saved Rocket.Chat credentials.")
    parser.add_argument("--show-rc-credentials-path", action="store_true", help="Print the local Rocket.Chat credential file path.")
    parser.add_argument("--listen-room", default=None, help="Bind the public showcase bot to one demo room name.")
    parser.add_argument("--listen-once", action="store_true", help="Process the current backlog once and exit.")
    parser.add_argument("--poll-interval", type=int, default=5, help="Seconds between Rocket.Chat polls.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.show_rc_credentials_path:
        print(credentials_path())
        return 0
    if args.clear_rc_credentials:
        deleted = delete_credentials()
        print("Deleted local Rocket.Chat credentials." if deleted else "No local Rocket.Chat credential file found.")
        return 0
    if args.configure_rc:
        path = prompt_and_save_credentials()
        print(f"Saved Rocket.Chat credentials to {path}")
        return 0
    registry_path = (_project_root() / args.registry).resolve()
    if args.listen_room:
        return run_room_listener(registry_path, args.listen_room, listen_once=args.listen_once, poll_interval=args.poll_interval)
    if args.demo_all or args.demo:
        return run_demo(registry_path, args.demo)
    return run_demo(registry_path, None)


if __name__ == "__main__":
    raise SystemExit(main())

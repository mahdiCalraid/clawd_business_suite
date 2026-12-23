from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import threading
import time
from pathlib import Path
from typing import Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from daemon.adapters.agy import AgyAdapter
from daemon.adapters.mock import MockAdapter
from daemon.env import load_repo_env
from daemon.core.matter import MatterState
from daemon.core.models import DEFAULT_AGENT_IDS
from daemon.core.models import get_default_model
from daemon.core.orchestrator import Orchestrator
from daemon.core.parser import parse_message
from daemon.core.resolver import MatterResolver
from daemon.rc.client import RocketChatClient
from daemon.rc.credentials import credentials_path, delete_credentials, prompt_and_save_credentials
from daemon.rc.poller import ChannelPoller

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("showcase.main")
load_repo_env(PROJECT_ROOT)
ACTIVE_RUNS: dict[str, dict] = {}
ACTIVE_RUNS_LOCK = threading.Lock()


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
    
    # Dynamically scan demos/ for mapped channels/matters
    demo_root = root / "demos"
    if demo_root.exists():
        for matter_file in sorted(demo_root.glob("**/acli/matter.json")):
            matter_dir = matter_file.parents[1]
            try:
                state = MatterState(str(matter_dir))
                matter_data = state.load_matter()
                channel_name = matter_data.get("channel", {}).get("name", "")
                workflow_name = matter_data.get("workflow_name", "")
                if not channel_name:
                    continue
                # Construct dynamic matter entry
                entry = {
                    "matter_id": matter_data.get("matter_id", matter_dir.name),
                    "workflow_name": workflow_name or channel_name,
                    "channel_name": channel_name,
                    "path": str(matter_dir.relative_to(root)),
                    "abs_path": str(matter_dir),
                    "instruction": "Listen for messages and reply.",
                    "default_agent": matter_data.get("default_agent", "mock"),
                    "default_responder": matter_data.get("default_responder", "mock"),
                }
                # Check if this channel name is already registered to avoid duplicates
                if not any(e["channel_name"] == channel_name for e in entries):
                    entries.append(entry)
            except Exception as e:
                log.warning("Failed to load demo matter at %s: %s", matter_file, e)

    resolver = MatterResolver()
    for entry in entries:
        resolver.register(entry["abs_path"])
    return entries, resolver


def _route_preview(matter_dir: str, message_text: str) -> tuple[str, str, str]:
    state = MatterState(matter_dir)
    matter = state.load_matter()
    settings = state.load_settings()
    agent_id, instruction = parse_message(message_text)
    if not agent_id:
        agent_id = os.environ.get("ACLI_DEFAULT_AGENT") or str(matter.get("default_responder") or matter.get("default_agent") or "mock")
    instruction = instruction or "Review the latest request and respond with the public showcase workflow."
    model = get_default_model(agent_id, settings)
    return agent_id, instruction, model


def _ack_text(agent_id: str, instruction: str, model: str = "") -> str:
    preview = instruction[:120] + ("..." if len(instruction) > 120 else "")
    model_suffix = f" [model: `{model}`]" if model else ""
    return (
        f"🔄 Routing to **{agent_id}**{model_suffix}: {preview}\n"
        f"> Shortcut: `!status {agent_id}`"
    )


def _handle_control_message(client: RocketChatClient, room_id: str, message_text: str) -> bool:
    parts = (message_text or "").strip().split()
    if not parts or parts[0].lower() != "!status":
        return False
    agent_id = parts[1].lstrip("@").lower() if len(parts) > 1 else ""
    with ACTIVE_RUNS_LOCK:
        runs = {
            key: value
            for key, value in ACTIVE_RUNS.items()
            if not agent_id or key == agent_id
        }
    if not runs:
        target = f" **@{agent_id}**" if agent_id else ""
        client.post_message(room_id, f"ℹ️ No active{target} run is currently tracked by this showcase daemon.")
        return True
    lines = []
    now = time.monotonic()
    for agent, run in sorted(runs.items()):
        elapsed = int(now - float(run.get("started", now)))
        lines.append(f"- **@{agent}** busy for {elapsed}s in `#{run.get('channel_name', '')}`")
    client.post_message(room_id, "🟢 Active showcase runs:\n" + "\n".join(lines))
    return True


def _run_message_with_updates(
    *,
    client: RocketChatClient,
    orchestrator: Orchestrator,
    matter_dir: str,
    message: dict,
    room_id: str,
    channel_name: str,
) -> None:
    message_text = str(message.get("msg") or "")
    username = str(message.get("u", {}).get("username") or "")
    message_id = str(message.get("_id") or "message")
    agent_id, instruction, model = _route_preview(matter_dir, message_text)
    client.post_message(room_id, _ack_text(agent_id, instruction, model))

    done = threading.Event()
    started = time.monotonic()
    with ACTIVE_RUNS_LOCK:
        ACTIVE_RUNS[agent_id] = {
            "started": started,
            "room_id": room_id,
            "channel_name": channel_name,
            "message_id": message_id,
        }

    def heartbeat() -> None:
        time.sleep(10)
        while not done.is_set():
            elapsed = int(time.monotonic() - started)
            client.post_message(
                room_id,
                f"⏱️ **@{agent_id}** is still working (Elapsed: {elapsed}s)\n"
                f"> Original message: `{message_id}`",
            )
            done.wait(15)

    beat_thread = threading.Thread(target=heartbeat, daemon=True, name=f"Heartbeat-{channel_name}-{message_id}")
    beat_thread.start()

    try:
        result = orchestrator.handle_message(
            matter_dir,
            message_text=message_text,
            username=username,
            room_id=room_id,
            channel_name=channel_name,
        )
        response_text = result.get("response_text", "")
        if response_text:
            client.post_message(room_id, response_text)
            log.info("Responded to %s in %s", message_id, channel_name)
        else:
            client.post_message(room_id, f"⚠️ **@{agent_id}** finished but returned no response text.")
            log.warning("No response text for %s in %s", message_id, channel_name)
    except Exception as exc:
        log.exception("Handler failed for %s in %s", message_id, channel_name)
        client.post_message(
            room_id,
            f"⚠️ **@{agent_id}** failed before completing the request.\n\nProblem: `{exc}`",
        )
    finally:
        with ACTIVE_RUNS_LOCK:
            current = ACTIVE_RUNS.get(agent_id)
            if current and current.get("message_id") == message_id:
                ACTIVE_RUNS.pop(agent_id, None)
        done.set()


def _dispatch_message_with_updates(
    *,
    client: RocketChatClient,
    orchestrator: Orchestrator,
    matter_dir: str,
    message: dict,
    room_id: str,
    channel_name: str,
    background: bool,
) -> None:
    if _handle_control_message(client, room_id, str(message.get("msg") or "")):
        return
    kwargs = {
        "client": client,
        "orchestrator": orchestrator,
        "matter_dir": matter_dir,
        "message": message,
        "room_id": room_id,
        "channel_name": channel_name,
    }
    if not background:
        _run_message_with_updates(**kwargs)
        return
    thread = threading.Thread(
        target=_run_message_with_updates,
        kwargs=kwargs,
        daemon=True,
        name=f"Run-{channel_name}-{message.get('_id', 'message')}",
    )
    thread.start()


def run_demo(registry_path: Path, demo_name: str | None = None) -> int:
    entries, _resolver = _load_runtime(registry_path)
    orchestrator = Orchestrator(adapters=_build_adapters())

    selected = [entry for entry in entries if demo_name in (None, entry["workflow_name"])]
    if not selected:
        raise SystemExit(f"No demo found for {demo_name!r}")

    exit_code = 0
    for entry in selected:
        result = orchestrator.run_demo(
            entry["abs_path"],
            workflow_name=entry["workflow_name"],
            instruction=entry["instruction"],
            agent_id=os.environ.get("ACLI_DEFAULT_AGENT") or entry.get("default_agent", "mock"),
        )
        event = result["routing_event"]
        if event["adapter_success"]:
            log.info(
                "%s: adapter %s reported success (requested %s) -> %s",
                entry["workflow_name"],
                event["adapter_agent"],
                event["requested_agent"],
                result["output_path"],
            )
        else:
            log.error(
                "%s: adapter %s reported failure (requested %s) -> %s",
                entry["workflow_name"],
                event["adapter_agent"],
                event["requested_agent"],
                result["transcript_path"],
            )
            exit_code = 1
    return exit_code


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
        _dispatch_message_with_updates(
            client=client,
            orchestrator=orchestrator,
            matter_dir=matter_dir,
            message=message,
            room_id=room_id,
            channel_name=room_name,
            background=not listen_once,
        )

    if listen_once:
        for message in poller.fetch_new_messages():
            on_message(message)
        return 0

    log.info("Listening to room %s with %ss poll interval", room_name, poll_interval)
    poller.poll_loop(on_message)
    return 0


def run_all_room_listeners(registry_path: Path, *, poll_interval: int) -> int:
    entries, resolver = _load_runtime(registry_path)
    client = RocketChatClient()
    client.login()
    own_username = client.username
    if not own_username:
        raise SystemExit("Rocket.Chat login succeeded but did not resolve a bot username.")

    orchestrator = Orchestrator(adapters=_build_adapters())
    threads: list[threading.Thread] = []

    for entry in entries:
        room_name = entry["channel_name"]
        room_id, endpoint_prefix = client.resolve_room_id(room_name)
        if not room_id:
            log.warning("Skipping unresolved Rocket.Chat room %s", room_name)
            continue
        matter_dir = resolver.resolve(room_id=room_id, channel_name=room_name)
        if not matter_dir:
            log.warning("Skipping room %s because no matter mapping resolved", room_name)
            continue

        poller = ChannelPoller(
            client,
            room_id,
            endpoint_prefix=endpoint_prefix,
            poll_interval=poll_interval,
            own_username=own_username,
        )

        def make_handler(bound_room_id: str, bound_room_name: str, bound_matter_dir: str):
            def on_message(message: dict) -> None:
                _dispatch_message_with_updates(
                    client=client,
                    orchestrator=orchestrator,
                    matter_dir=bound_matter_dir,
                    message=message,
                    room_id=bound_room_id,
                    channel_name=bound_room_name,
                    background=True,
                )
            return on_message

        thread = threading.Thread(
            target=poller.poll_loop,
            args=(make_handler(room_id, room_name, matter_dir),),
            daemon=True,
            name=f"Poller-{room_name}",
        )
        thread.start()
        threads.append(thread)
        log.info("Started poller for #%s (%s)", room_name, room_id)

    if not threads:
        raise SystemExit("No Rocket.Chat demo rooms resolved; nothing to listen to.")
    log.info("Listening on %s demo room(s). Press Ctrl+C to stop.", len(threads))
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("Showcase daemon shutting down.")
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
    parser.add_argument("--listen-all", action="store_true", help="Listen to every room declared in the matters registry.")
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
    if args.listen_all:
        return run_all_room_listeners(registry_path, poll_interval=args.poll_interval)
    if args.listen_room:
        return run_room_listener(registry_path, args.listen_room, listen_once=args.listen_once, poll_interval=args.poll_interval)
    if args.demo_all or args.demo:
        return run_demo(registry_path, args.demo)
    return run_demo(registry_path, None)


if __name__ == "__main__":
    raise SystemExit(main())

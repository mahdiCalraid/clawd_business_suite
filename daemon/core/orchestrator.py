from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

from daemon.readers.context_files import load_context_files

from .context import build_public_context
from .matter import MatterState
from .models import get_default_model
from .parser import parse_message
from .registry import RunRegistry


class Orchestrator:
    """Public showcase orchestrator with intentionally simple routing."""

    def __init__(self, adapters: Dict[str, Any]):
        self.adapters = adapters
        self.registry = RunRegistry()

    def run_demo(self, matter_dir: str, *, workflow_name: str, instruction: str, agent_id: str = "mock") -> Dict[str, Any]:
        return self._execute(matter_dir, workflow_name=workflow_name, instruction=instruction, agent_id=agent_id)

    def handle_message(
        self,
        matter_dir: str,
        *,
        message_text: str,
        username: str = "",
        room_id: str = "",
        channel_name: str = "",
    ) -> Dict[str, Any]:
        state = MatterState(matter_dir)
        matter = state.load_matter()
        workflow_name = str(matter.get("workflow_name") or Path(matter_dir).name)
        agent_id, instruction = parse_message(message_text)
        if not agent_id:
            agent_id = os.environ.get("ACLI_DEFAULT_AGENT") or str(matter.get("default_responder") or matter.get("default_agent") or "mock")
        instruction = instruction or "Review the latest request and respond with the public showcase workflow."
        result = self._execute(
            matter_dir,
            workflow_name=workflow_name,
            instruction=instruction,
            agent_id=agent_id,
            metadata={
                "source": "rocketchat",
                "room_id": room_id,
                "channel_name": channel_name,
                "username": username,
                "message_preview": message_text[:240],
            },
        )
        return {
            **result,
            "should_reply": bool(result["result"].get("response")),
            "response_text": result["result"].get("response", ""),
        }

    def _execute(
        self,
        matter_dir: str,
        *,
        workflow_name: str,
        instruction: str,
        agent_id: str,
        metadata: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        state = MatterState(matter_dir)
        matter = state.load_matter()
        settings = state.load_settings()
        requested_agent = agent_id
        if agent_id == "agy":
            from daemon.adapters.agy import _find_agy_binary
            try:
                _find_agy_binary()
            except FileNotFoundError:
                import logging
                logging.getLogger("showcase.orchestrator").warning(
                    "Google Antigravity CLI ('agy') not found on this machine. "
                    "Gracefully falling back to 'mock' adapter for showcase purposes."
                )
                agent_id = "mock"

        if agent_id not in self.adapters:
            raise ValueError(f"Unsupported agent {agent_id!r} in the public showcase.")
        adapter = self.adapters[agent_id]
        context_files = load_context_files(matter_dir, matter.get("context_files", []))
        prompt = build_public_context(
            matter_dir, workflow_name, instruction, context_files=context_files,
        )
        model = get_default_model(agent_id, settings)
        
        try:
            result = adapter.start_session(
                prompt=prompt,
                matter_dir=matter_dir,
                model=model,
                workflow_name=workflow_name,
                agent_id=agent_id,
                allowed_read_dirs=matter.get("allowed_read_dirs", []),
                allowed_write_dirs=matter.get("allowed_write_dirs", []),
            )
        except FileNotFoundError as exc:
            if agent_id == "agy":
                import logging
                logging.getLogger("showcase.orchestrator").warning(
                    f"Google Antigravity CLI ('agy') failed to start ({exc}). "
                    "Gracefully falling back to 'mock' adapter for showcase purposes."
                )
                agent_id = "mock"
                adapter = self.adapters["mock"]
                model = get_default_model(agent_id, settings)
                result = adapter.start_session(
                    prompt=prompt,
                    matter_dir=matter_dir,
                    model=model,
                    workflow_name=workflow_name,
                    agent_id=agent_id,
                    allowed_read_dirs=matter.get("allowed_read_dirs", []),
                    allowed_write_dirs=matter.get("allowed_write_dirs", []),
                )
            else:
                raise
        if not result.get("success") and not str(result.get("response") or "").strip():
            error = str(result.get("error") or result.get("stderr") or "Unknown agent failure.").strip()
            if agent_id == "agy" and not (error or "").strip():
                error = "AGY did not return an error message."
            result["response"] = (
                f"Agent @{agent_id} could not complete the request.\n\n"
                f"Problem: {error}\n\n"
                "Check that the agent executable is installed and authenticated, and that the required API key or local credentials are available."
            )
        session_id = result.get("native_session_id") or result.get("session_id") or ""
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "demo",
            "workflow_name": workflow_name,
            "requested_agent": requested_agent,
            "target_agent": agent_id,
            "adapter_agent": result.get("agent_id") or agent_id,
            "adapter_success": bool(result.get("success")),
            "reported_model": result.get("selected_model") or result.get("model") or None,
            "session_id": session_id or None,
            "context_files": list(context_files),
            "instruction": instruction,
            "result_summary": result.get("response", "")[:240],
        }
        if metadata:
            event.update(metadata)
        state.append_routing_event(event)
        output_path = Path(matter_dir) / "output.md"
        output_path.write_text(result.get("response", ""), encoding="utf-8")
        transcript_path = Path(matter_dir) / "transcript.json"
        transcript_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        self.registry.register_run(matter_dir, agent_id, {"workflow": workflow_name, "session_id": session_id})
        return {
            "matter": matter,
            "result": result,
            "output_path": str(output_path),
            "transcript_path": str(transcript_path),
            "routing_event": event,
        }

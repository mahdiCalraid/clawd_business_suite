"""
ACLI Antigravity CLI Adapter — public showcase version.

Wraps Google's Antigravity CLI (`agy`) for non-interactive execution.

CLI contract:
  - New session:    agy --print [--print-timeout <DURATION>] <PROMPT>
  - Resume session: agy --conversation <ID> --print [--print-timeout <DURATION>] <PROMPT>

Configuration via environment variables:
  GEMINI_CONFIG_DIR      Override ~/.gemini (default: ~/.gemini)
  ACLI_AGY_CONTROL_DIR   Override the tmux model-selector workspace
                         (default: ~/.config/clawd_business_suite/agy_control)
"""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .base import AgentAdapter

log = logging.getLogger("acli.adapters.agy")

_AGY_BIN_CANDIDATES = [
    "agy",
    "~/.local/bin/agy",
    "/opt/homebrew/bin/agy",
]

_MODEL_SELECTION_LOCK = threading.Lock()


def _expand_candidate(candidate: str) -> str:
    return str(Path(candidate).expanduser())


def _find_agy_binary() -> str:
    for candidate in _AGY_BIN_CANDIDATES:
        expanded = _expand_candidate(candidate)
        if "/" in expanded:
            if Path(expanded).exists():
                return expanded
        else:
            found = shutil.which(expanded)
            if found:
                return found
    raise FileNotFoundError(
        "agy executable not found. Checked: " + ", ".join(_AGY_BIN_CANDIDATES)
    )


def _default_control_workspace() -> Path:
    env_val = os.environ.get("ACLI_AGY_CONTROL_DIR", "")
    if env_val:
        return Path(env_val).expanduser()
    return Path(__file__).resolve().parents[2] / ".acli_agy_control"


class AgyAdapter(AgentAdapter):
    """Adapter for Google Antigravity CLI in print mode."""

    def __init__(self, bin_path: Optional[str] = None):
        self._agy_cmd: Optional[List[str]] = [bin_path] if bin_path else None
        self._session_index: Dict[str, str] = {}
        self.gemini_dir = Path(
            os.environ.get("GEMINI_CONFIG_DIR", os.path.expanduser("~/.gemini"))
        )
        self.agy_cli_dir = self.gemini_dir / "antigravity-cli"
        self._control_workspace = _default_control_workspace()
        self._control_workspace.mkdir(parents=True, exist_ok=True)

    @property
    def agy_cmd(self) -> List[str]:
        if self._agy_cmd is None:
            self._agy_cmd = [_find_agy_binary()]
        return self._agy_cmd

    def _build_env(self) -> Dict[str, str]:
        env = {**os.environ, "TERM": "xterm-256color"}
        env["GEMINI_CONFIG_DIR"] = str(self.gemini_dir)
        return env

    @staticmethod
    def _session_dir(matter_dir: str) -> Path:
        return Path(matter_dir).expanduser().resolve() / "acli" / "agy_sessions"

    def _session_path(self, matter_dir: str, session_id: str) -> Path:
        return self._session_dir(matter_dir) / f"{session_id}.json"

    def _write_session_record(
        self,
        matter_dir: str,
        session_id: str,
        record: Dict[str, Any],
    ) -> None:
        session_dir = self._session_dir(matter_dir)
        session_dir.mkdir(parents=True, exist_ok=True)
        record_path = self._session_path(matter_dir, session_id)
        record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        self._session_index[session_id] = str(record_path)

    def _find_record_path(self, matter_dir: str, session_id: str) -> Optional[Path]:
        indexed = self._session_index.get(session_id)
        if indexed:
            path = Path(indexed)
            if path.exists():
                return path

        if matter_dir:
            record_path = self._session_path(matter_dir, session_id)
            if record_path.exists():
                return record_path

        for root in (Path.home(), Path.cwd()):
            try:
                matches = list(
                    root.expanduser()
                    .resolve()
                    .glob(f"**/acli/agy_sessions/{session_id}.json")
                )
            except Exception:
                continue
            if matches:
                return matches[0]
        return None

    def _read_session_record(
        self,
        matter_dir: str,
        session_id: str,
    ) -> Optional[Dict[str, Any]]:
        record_path = self._find_record_path(matter_dir, session_id)
        if not record_path:
            return None
        try:
            payload = json.loads(record_path.read_text(encoding="utf-8"))
            return payload if isinstance(payload, dict) else None
        except Exception as exc:
            log.warning("Could not read AGY session record %s: %s", record_path, exc)
            return None

    def _latest_session_record(self, matter_dir: str) -> Optional[Dict[str, Any]]:
        session_dir = self._session_dir(matter_dir)
        if not session_dir.exists():
            return None
        latest_path = None
        latest_mtime = -1.0
        for path in session_dir.glob("*.json"):
            try:
                mtime = path.stat().st_mtime
            except Exception:
                continue
            if mtime > latest_mtime:
                latest_mtime = mtime
                latest_path = path
        if not latest_path:
            return None
        try:
            payload = json.loads(latest_path.read_text(encoding="utf-8"))
            if isinstance(payload, dict):
                payload.setdefault("_file_path", str(latest_path))
                return payload
        except Exception as exc:
            log.warning("Could not read AGY session file %s: %s", latest_path, exc)
        return None

    @staticmethod
    def _effective_include_directories(kwargs: Dict[str, Any]) -> List[str]:
        return (
            kwargs.get("include_directories")
            or (kwargs.get("allowed_read_dirs") or []) + (kwargs.get("allowed_write_dirs") or [])
        )

    def _add_dir_flags(self, matter_dir: str, kwargs: Dict[str, Any]) -> List[str]:
        matter_root = str(Path(matter_dir).resolve())
        flags: List[str] = []
        seen = {matter_root}
        for path in self._effective_include_directories(kwargs):
            if not path:
                continue
            abs_path = str(Path(path).resolve())
            if abs_path in seen or not Path(abs_path).exists():
                continue
            seen.add(abs_path)
            flags += ["--add-dir", abs_path]
        return flags

    def _new_log_path(self) -> Path:
        return self.agy_cli_dir / "log" / f"acli-{int(time.time() * 1000)}.log"

    @staticmethod
    def _parse_conversation_id(log_text: str) -> str:
        patterns = [
            r"Created conversation ([0-9a-f-]+)",
            r"Print mode: conversation=([0-9a-f-]+)",
            r"Streaming conversation ([0-9a-f-]+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, log_text)
            if match:
                return match.group(1)
        return ""

    @staticmethod
    def _parse_model_label(log_text: str) -> str:
        matches = re.findall(
            r'Propagating selected model override to backend: label="([^"]+)"',
            log_text or "",
        )
        return matches[-1] if matches else ""

    @staticmethod
    def _extract_response(stdout: str) -> str:
        return (stdout or "").strip()

    @staticmethod
    def _extract_latest_transcript_response(transcript_path: Path) -> str:
        if not transcript_path.exists():
            return ""
        latest = ""
        try:
            for raw_line in transcript_path.read_text(
                encoding="utf-8",
                errors="replace",
            ).splitlines():
                raw_line = raw_line.strip()
                if not raw_line:
                    continue
                try:
                    payload = json.loads(raw_line)
                except Exception:
                    continue
                if (
                    payload.get("source") == "MODEL"
                    and payload.get("type") == "PLANNER_RESPONSE"
                ):
                    content = payload.get("content")
                    if isinstance(content, str) and content.strip():
                        latest = content.strip()
        except Exception:
            return ""
        return latest

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _tmux_capture(session_name: str) -> str:
        result = subprocess.run(
            ["tmux", "capture-pane", "-pt", session_name, "-S", "-220"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            check=False,
        )
        return result.stdout or ""

    @staticmethod
    def _menu_lines(capture_text: str) -> List[str]:
        lines: List[str] = []
        in_menu = False
        for raw_line in (capture_text or "").splitlines():
            line = raw_line.rstrip()
            if "Switch Model" in line:
                in_menu = True
                continue
            if not in_menu:
                continue
            if line.strip().startswith("Keyboard:"):
                break
            stripped = line.strip()
            if not stripped:
                continue
            if (
                stripped.startswith(">")
                or stripped.startswith("Gemini ")
                or stripped.startswith("Claude ")
                or stripped.startswith("GPT-OSS")
            ):
                lines.append(stripped)
        return lines

    def _select_model_via_ui(self, model_label: str) -> None:
        target_model = (model_label or "").strip()
        if not target_model or target_model.lower() == "default":
            return

        session_name = f"acli_agy_model_{int(time.time() * 1000)}"
        env = self._build_env()
        try:
            subprocess.run(
                [
                    "tmux",
                    "new-session",
                    "-d",
                    "-s",
                    session_name,
                    "-c",
                    str(self._control_workspace),
                    self.agy_cmd[0],
                ],
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )

            ready = False
            for _ in range(40):
                captured = self._tmux_capture(session_name)
                if "Do you trust the contents of this project?" in captured:
                    subprocess.run(
                        ["tmux", "send-keys", "-t", session_name, "Enter"],
                        check=False,
                    )
                if "? for shortcuts" in captured:
                    ready = True
                    break
                time.sleep(0.25)
            if not ready:
                raise RuntimeError("AGY model selector did not reach the prompt")

            subprocess.run(
                ["tmux", "send-keys", "-t", session_name, "/model", "Enter"],
                check=False,
            )

            menu_lines: List[str] = []
            for _ in range(40):
                captured = self._tmux_capture(session_name)
                menu_lines = self._menu_lines(captured)
                if menu_lines:
                    break
                time.sleep(0.25)
            if not menu_lines:
                raise RuntimeError("AGY model menu did not appear")

            current_index = 0
            target_index = -1
            labels: List[str] = []
            for idx, line in enumerate(menu_lines):
                normalized = line[1:].strip() if line.startswith(">") else line.strip()
                normalized = re.sub(r"\s+\(current\)\s*$", "", normalized).strip()
                labels.append(normalized)
                if "(current)" in line:
                    current_index = idx
                if normalized == target_model:
                    target_index = idx

            if target_index < 0:
                raise RuntimeError(
                    f"AGY model '{target_model}' not found in selector: {labels}"
                )

            diff = target_index - current_index
            key = "Down" if diff > 0 else "Up"
            for _ in range(abs(diff)):
                subprocess.run(
                    ["tmux", "send-keys", "-t", session_name, key],
                    check=False,
                )
            subprocess.run(
                ["tmux", "send-keys", "-t", session_name, "Enter"],
                check=False,
            )

            confirmed = False
            for _ in range(40):
                captured = self._tmux_capture(session_name)
                if (
                    f"Model set to {target_model}" in captured
                    or captured.rstrip().endswith(target_model)
                ):
                    confirmed = True
                    break
                time.sleep(0.25)
            if not confirmed:
                raise RuntimeError(
                    f"AGY did not confirm model switch to '{target_model}'"
                )
        finally:
            subprocess.run(
                ["tmux", "kill-session", "-t", session_name],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )

    def _run_prompt(
        self,
        session_id: str,
        prompt: str,
        matter_dir: str,
        *,
        model: Optional[str],
        conversation_id: str = "",
        **kwargs,
    ) -> Dict[str, Any]:
        timeout = int(kwargs.get("timeout", 600) or 600)
        log_file = kwargs.get("log_file") or str(self._new_log_path())
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)

        try:
            with _MODEL_SELECTION_LOCK:
                self._select_model_via_ui((model or "").strip())

                cmd = self.agy_cmd + [
                    "--log-file",
                    log_file,
                    "--sandbox",
                    "--print-timeout",
                    f"{timeout}s",
                ]
                cmd += self._add_dir_flags(matter_dir, kwargs)
                if conversation_id:
                    cmd += ["--conversation", conversation_id]
                cmd += ["--print", prompt]

                env = self._build_env()
                try:
                    process = subprocess.run(
                        cmd,
                        cwd=matter_dir,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        stdin=subprocess.DEVNULL,
                        text=True,
                        env=env,
                        timeout=timeout,
                    )
                    result: Dict[str, Any] = {
                        "success": process.returncode == 0,
                        "stdout": process.stdout,
                        "stderr": process.stderr,
                        "exit_code": process.returncode,
                    }
                    if not result["success"]:
                        result["error"] = (
                            process.stderr.strip()
                            or f"agy exited with code {process.returncode}"
                        )
                except subprocess.TimeoutExpired:
                    result = {
                        "success": False,
                        "error": f"agy timed out after {timeout}s",
                        "exit_code": -1,
                        "stdout": "",
                        "stderr": "",
                        "timed_out": True,
                        "timeout_seconds": timeout,
                    }
                except FileNotFoundError:
                    result = {
                        "success": False,
                        "error": f"agy binary not found at {self.agy_cmd[0]}",
                        "exit_code": 127,
                        "stdout": "",
                        "stderr": "",
                    }
        except Exception as exc:
            return {
                "success": False,
                "error": str(exc),
                "exit_code": 1,
                "stdout": "",
                "stderr": "",
            }

        try:
            log_text = Path(log_file).read_text(encoding="utf-8", errors="replace")
        except Exception:
            log_text = ""

        resolved_conversation_id = conversation_id or self._parse_conversation_id(log_text)
        transcript_path: Optional[Path] = None
        if resolved_conversation_id:
            transcript_path = (
                self.agy_cli_dir
                / "brain"
                / resolved_conversation_id
                / ".system_generated"
                / "logs"
                / "transcript.jsonl"
            )
        response_text = (
            self._extract_latest_transcript_response(transcript_path)
            if transcript_path
            else ""
        ) or self._extract_response(result.get("stdout", ""))
        resolved_model = self._parse_model_label(log_text) or (model or "")
        timestamp = self._now_iso()

        effective_session_id = resolved_conversation_id or session_id
        record = self._read_session_record(matter_dir, effective_session_id) or {
            "session_id": effective_session_id,
            "agent_id": "agy",
            "conversation_id": resolved_conversation_id,
            "matter_dir": str(Path(matter_dir).resolve()),
            "turns": [],
        }
        record["session_id"] = effective_session_id
        record["conversation_id"] = resolved_conversation_id
        record["matter_dir"] = str(Path(matter_dir).resolve())
        record["timestamp"] = timestamp
        record["prompt"] = prompt
        record["response"] = response_text
        record["model"] = resolved_model
        record["status"] = "completed" if result.get("success") else "failed"
        record["log_file"] = log_file
        if transcript_path:
            record["transcript_path"] = str(transcript_path)

        turns = list(record.get("turns") or [])
        turns.append(
            {
                "timestamp": timestamp,
                "prompt": prompt,
                "response": response_text,
                "model": resolved_model,
                "success": bool(result.get("success")),
            }
        )
        record["turns"] = turns[-40:]
        self._write_session_record(matter_dir, effective_session_id, record)

        result["native_session_id"] = effective_session_id
        result["response"] = response_text
        result["selected_model"] = resolved_model
        result["session_lookup_dir"] = matter_dir
        result["log_file"] = log_file
        return result

    def start_session(
        self,
        prompt: str,
        matter_dir: str,
        model: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        session_id = f"agy_{int(time.time() * 1000)}"
        log.info("Starting AGY session %s in %s", session_id, matter_dir)
        return self._run_prompt(session_id, prompt, matter_dir, model=model, **kwargs)

    def resume_session(
        self,
        session_id: str,
        prompt: str,
        matter_dir: str,
        model: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        record = (
            self._read_session_record(matter_dir, session_id)
            or self._read_session_record("", session_id)
            or {}
        )
        conversation_id = str(record.get("conversation_id") or session_id or "")
        actual_session_id = session_id or conversation_id or f"agy_{int(time.time() * 1000)}"
        log.info(
            "Resuming AGY session %s (conversation=%s) in %s",
            actual_session_id,
            conversation_id,
            matter_dir,
        )
        return self._run_prompt(
            actual_session_id,
            prompt,
            matter_dir,
            model=model,
            conversation_id=conversation_id,
            **kwargs,
        )

    def list_sessions(self, matter_dir: str) -> List[Dict[str, Any]]:
        session_dir = self._session_dir(matter_dir)
        if not session_dir.exists():
            return []
        sessions: List[Dict[str, Any]] = []
        for path in sorted(
            session_dir.glob("*.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        ):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(record, dict):
                continue
            sessions.append(
                {
                    "session_id": record.get("session_id") or path.stem,
                    "updated_at": path.stat().st_mtime,
                    "file_path": str(path),
                    "status": record.get("status", "completed"),
                    "conversation_id": record.get("conversation_id", ""),
                }
            )
        return sessions

    def resolve_active_session(self, matter_dir: str) -> Optional[str]:
        latest = self._latest_session_record(matter_dir)
        if not latest:
            return None
        return str(latest.get("session_id") or "")

    def read_transcript(self, session_id: str) -> List[Dict[str, Any]]:
        record = self._read_session_record("", session_id)
        if not record:
            return []

        events: List[Dict[str, Any]] = [
            {
                "type": "session_meta",
                "timestamp": str(record.get("timestamp") or ""),
                "payload": {
                    "id": session_id,
                    "agent_id": "agy",
                    "model": str(record.get("model") or ""),
                    "status": str(record.get("status") or ""),
                    "conversation_id": str(record.get("conversation_id") or ""),
                },
            }
        ]
        for turn in record.get("turns", []):
            timestamp = str(turn.get("timestamp") or "")
            prompt = str(turn.get("prompt") or "")
            response = str(turn.get("response") or "")
            if prompt:
                events.append(
                    {
                        "type": "event_msg",
                        "timestamp": timestamp,
                        "payload": {"type": "user_message", "message": prompt},
                    }
                )
            if response:
                events.append(
                    {
                        "type": "event_msg",
                        "timestamp": timestamp,
                        "payload": {"type": "agent_message", "message": response},
                    }
                )
                events.append(
                    {
                        "type": "event_msg",
                        "timestamp": timestamp,
                        "payload": {"type": "task_complete", "last_agent_message": response},
                    }
                )
        return events

    def get_last_response(self, session_id: str) -> Optional[str]:
        record = self._read_session_record("", session_id)
        if record:
            response = str(record.get("response") or "").strip()
            if response:
                return response
        return None

    def check_status(self, session_id: str) -> str:
        record = self._read_session_record("", session_id)
        if record:
            return str(record.get("status") or "completed")
        return "idle"

    def stop_session(self, matter_dir: str, **kwargs) -> bool:
        return False

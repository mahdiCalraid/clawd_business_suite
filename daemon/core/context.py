"""Public context builder stub."""

from __future__ import annotations

import json

from daemon.readers import load_payload


def build_public_context(matter_dir: str, workflow_name: str, instruction: str) -> str:
    payload = load_payload(matter_dir)
    return (
        "This is the public showcase context builder.\n"
        "Production routing and context assembly are intentionally private.\n\n"
        f"Workflow: {workflow_name}\n"
        f"Instruction: {instruction}\n"
        f"Input payload:\n{json.dumps(payload, indent=2)}\n"
    )

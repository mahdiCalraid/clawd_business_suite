"""Public context builder stub."""

from __future__ import annotations

import json

from daemon.readers import load_payload


def build_public_context(matter_dir: str, workflow_name: str, instruction: str) -> str:
    payload = load_payload(matter_dir)
    return (
        "You are the reply agent for a public Rocket.Chat showcase.\n"
        "Respond to the business request directly in plain text.\n"
        "Do not create files.\n"
        "Do not run commands.\n"
        "Do not browse.\n"
        "Do not use tools.\n"
        "Do not propose UI mockups, code changes, or extra deliverables.\n"
        "Use only the workflow name, the user instruction, and the payload below.\n"
        "Return a concise operator-ready answer that fits naturally in a Rocket.Chat message.\n"
        "If there is a conflict or risk, state it clearly first, then give the recommended next action.\n\n"
        "This is the public showcase context builder.\n"
        "Production routing and context assembly are intentionally private.\n\n"
        f"Workflow: {workflow_name}\n"
        f"Instruction: {instruction}\n"
        f"Input payload:\n{json.dumps(payload, indent=2)}\n"
    )

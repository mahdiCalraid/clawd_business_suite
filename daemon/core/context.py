"""Public context builder stub."""

from __future__ import annotations

import json

from daemon.readers import load_payload


def build_public_context(matter_dir: str, workflow_name: str, instruction: str) -> str:
    payload = load_payload(matter_dir)
    
    # Read agent profile if declared in matter config
    profile_content = ""
    try:
        matter_file = Path(matter_dir) / "acli" / "matter.json"
        if matter_file.exists():
            matter_data = json.loads(matter_file.read_text(encoding="utf-8"))
            profile_name = matter_data.get("agent_profile")
            if profile_name:
                # Resolve relative path to agent_profiles/ (either nested in demo/ or locally)
                candidates = [
                    Path(matter_dir) / ".." / ".." / "agent_profiles" / f"{profile_name}.md",
                    Path(matter_dir) / "agent_profiles" / f"{profile_name}.md",
                ]
                for candidate in candidates:
                    if candidate.exists():
                        profile_content = candidate.read_text(encoding="utf-8")
                        break
    except Exception:
        pass

    system_persona = ""
    if profile_content:
        system_persona = (
            "=== AGENT PROFILE & SYSTEM INSTRUCTIONS ===\n"
            f"{profile_content.strip()}\n"
            "===========================================\n\n"
        )

    return (
        f"{system_persona}"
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

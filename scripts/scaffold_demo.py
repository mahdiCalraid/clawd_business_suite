#!/usr/bin/env python3
"""
scripts/scaffold_demo.py — Scaffold a new demo from the demos/general/ template.

Usage:
  python3 scripts/scaffold_demo.py --name "Small Bakery" --business-type "artisan bakery"
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEMOS_DIR = PROJECT_ROOT / "demos"
TEMPLATE_DIR = DEMOS_DIR / "general"


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")
    if not slug:
        raise ValueError("slug cannot be empty")
    return slug


def slug_to_dashes(slug: str) -> str:
    return slug.replace("_", "-")


def apply_template_vars(text: str, vars: dict) -> str:
    for key, value in vars.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def scaffold(name: str, business_type: str) -> Path:
    slug = slugify(name)
    slug_dashes = slug_to_dashes(slug)
    dest = DEMOS_DIR / slug

    if dest.exists():
        raise FileExistsError(f"Demo folder already exists: {dest.relative_to(PROJECT_ROOT)}")

    template_vars = {
        "slug": slug,
        "slug_dashes": slug_dashes,
        "display_name": name,
        "business_type": business_type,
        "description": f"Demo of clawd business suite for a {business_type}.",
        "primary_desk_purpose": "Main operational channel",
        "knowledge_desk_purpose": "Policy lookup and document Q&A",
        "sixty_second_scenario": f'Ask: "What are the current priorities?" and see the agent work from real business files.',
        "wow_flow_1": "Summarize current priorities and active tasks",
        "wow_flow_2": "Answer a policy question from internal documents",
        "wow_flow_3": "Draft a document or communication grounded in the business context",
    }

    shutil.copytree(TEMPLATE_DIR, dest)

    for path in dest.rglob("*"):
        if path.is_file():
            try:
                text = path.read_text(encoding="utf-8")
                updated = apply_template_vars(text, template_vars)
                if updated != text:
                    path.write_text(updated, encoding="utf-8")
            except UnicodeDecodeError:
                pass

    manifest_path = dest / "manifest.json"
    if manifest_path.exists():
        manifest_path.rename(manifest_path.parent / "manifest.json")
    template_manifest = dest / "manifest.template.json"
    if template_manifest.exists():
        manifest_text = template_manifest.read_text(encoding="utf-8")
        manifest_text = apply_template_vars(manifest_text, template_vars)
        manifest_data = json.loads(manifest_text)
        (dest / "manifest.json").write_text(json.dumps(manifest_data, indent=2) + "\n", encoding="utf-8")
        template_manifest.unlink()

    return dest


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a new demo from the demos/general/ template."
    )
    parser.add_argument("--name", required=True, help='Display name, e.g. "Small Bakery"')
    parser.add_argument("--business-type", required=True, help='Short descriptor, e.g. "artisan bakery"')
    args = parser.parse_args()

    try:
        dest = scaffold(args.name, args.business_type)
        print(f"Scaffolded: {dest.relative_to(PROJECT_ROOT)}")
        print(f"Next steps:")
        print(f"  1. Edit {dest.relative_to(PROJECT_ROOT)}/manifest.json")
        print(f"  2. Add real content to general_files/ and policy_files/")
        print(f"  3. Write agent instructions in agent_profiles/")
        print(f"  4. Run: ./scripts/deploy_demo.sh {dest.name}")
        return 0
    except FileExistsError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

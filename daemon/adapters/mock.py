from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from .base import AgentAdapter


class MockAdapter(AgentAdapter):
    def start_session(self, prompt: str, matter_dir: str, model: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        workflow_name = kwargs.get("workflow_name", "demo")
        payload = {}
        payload_path = Path(matter_dir) / "input.json"
        if payload_path.exists():
            try:
                payload = json.loads(payload_path.read_text(encoding="utf-8"))
            except Exception:
                pass
        response = self._build_response(workflow_name, payload)
        return {
            "success": True,
            "session_id": str(uuid.uuid4()),
            "agent_id": "mock",
            "model": model or "showcase-v1",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "prompt": prompt,
            "response": response,
        }

    def _build_response(self, workflow_name: str, payload: Dict[str, Any]) -> str:
        # 1. Executive Assistant
        if workflow_name == "executive_assistant":
            schedule = payload.get("today_schedule", [])
            conflicts = payload.get("conflicts", [])
            bullet_schedule = "\n".join(f"- {s}" for s in schedule)
            bullet_conflicts = "\n".join(f"- {c}" for c in conflicts)
            return (
                "# Executive Assistant Handoff\n\n"
                "## Today's Schedule\n"
                f"{bullet_schedule or '- No appointments scheduled.'}\n\n"
                "## Calendar Conflicts Detected\n"
                f"{bullet_conflicts or '- No scheduling conflicts found.'}\n\n"
                "## Draft Reply to Alerts\n"
                f"{payload.get('draft_reply', 'N/A')}\n"
            )
        
        # 2. Contract Desk
        if workflow_name == "contract_desk":
            clauses = payload.get("critical_clauses", [])
            risks = payload.get("risk_assessment", [])
            bullet_clauses = "\n".join(f"- {c}" for c in clauses)
            bullet_risks = "\n".join(f"- {r}" for r in risks)
            return (
                "# Contract Review Summary\n\n"
                f"- Contract Type: {payload.get('contract_type', 'Generic Agreement')}\n"
                f"- Parties: {payload.get('parties', 'N/A')}\n\n"
                "## Critical Clauses Reviewed\n"
                f"{bullet_clauses}\n\n"
                "## Red-Flag Risk Assessment\n"
                f"{bullet_risks}\n"
            )
        
        # 3. Inventory Ops
        if workflow_name == "inventory_ops":
            stock_data = payload.get("stockouts", [])
            bullet_stock = "\n".join(f"- {item.get('sku', 'N/A')}: current stock {item.get('stock', 0)} (min required {item.get('min_required', 0)})" for item in stock_data)
            return (
                "# Stockroom Intelligence & Inventory Report\n\n"
                f"- Total Skus Tracked: {payload.get('total_skus', 0)}\n"
                f"- Status: {payload.get('status', 'OK')}\n\n"
                "## Critical Stockouts & Reorder Alerts\n"
                f"{bullet_stock}\n"
            )
        
        # 4. Knowledge Desk
        if workflow_name == "knowledge_desk":
            results = payload.get("search_results", [])
            bullet_results = "\n".join(f"- [{res.get('source', 'Unknown')}] {res.get('snippet', '')}" for res in results)
            return (
                "# Knowledge Search Result\n\n"
                f"## Query\n\"{payload.get('query', '')}\"\n\n"
                f"## Executive Answer\n{payload.get('answer', 'No answer found.')}\n\n"
                "## Citations & Sources\n"
                f"{bullet_results}\n"
            )
        
        # 5. Signal Watch
        if workflow_name == "signal_watch":
            alerts = payload.get("alerts", [])
            bullet_alerts = "\n".join(f"- [{a.get('category', 'ALERT')}] {a.get('source', '')}: {a.get('summary', '')}" for a in alerts)
            return (
                "# Signal Watch Intelligence Feed\n\n"
                "## Inbound Alerts Triage\n"
                f"{bullet_alerts}\n\n"
                f"## Recommended Action Plan\n{payload.get('recommended_action', 'N/A')}\n"
            )
        
        # 6. Decision Lab
        if workflow_name == "decision_lab":
            constraints = payload.get("constraints", [])
            bullet_constraints = "\n".join(f"- {c.get('name', 'N/A')}: limit {c.get('limit', '')} (projected {c.get('projected', '')})" for c in constraints)
            return (
                "# Decision Lab Budget & Strategy Projection\n\n"
                f"## Feasibility Status: {payload.get('status', 'Unverified')}\n\n"
                "## Constraints Evaluated\n"
                f"{bullet_constraints}\n\n"
                f"## Strategic Optimization Recommendation\n{payload.get('recommendation', 'N/A')}\n"
            )

        # Legacy stubs
        if workflow_name == "document_intake":
            return (
                "# Document Intake Summary\n\n"
                f"- Vendor: {payload.get('vendor', 'N/A')}\n"
                f"- Invoice number: {payload.get('invoice_number', 'N/A')}\n"
                f"- Amount due: {payload.get('amount_due', 'N/A')}\n"
                f"- Due date: {payload.get('due_date', 'N/A')}\n"
                f"- Recommended next action: Route to finance review.\n"
            )
        
        return "# Demo\n\nNo workflow output available."

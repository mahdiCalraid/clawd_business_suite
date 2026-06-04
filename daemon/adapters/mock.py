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
        response = self._build_response(workflow_name, payload, prompt=prompt)
        return {
            "success": True,
            "session_id": str(uuid.uuid4()),
            "agent_id": "mock",
            "model": model or "showcase-v1",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "prompt": prompt,
            "response": response,
        }

    def _build_response(self, workflow_name: str, payload: Dict[str, Any], prompt: str = "") -> str:
        # --- Demo Gallery Smart Mock Responders ---
        # Check for apex-executive-desk
        if workflow_name == "apex-executive-desk":
            prompt_lower = (prompt or "").lower()
            if "priority" in prompt_lower or "priorities" in prompt_lower or "monday" in prompt_lower or "briefing" in prompt_lower:
                return (
                    "# Apex Corp — Executive Desk\n\n"
                    "Based on the weekly priorities document, here is the executive briefing for this week:\n\n"
                    "## High Priority Actions\n"
                    "- **Finalize Q2 board report** — Owner: CEO — Due: June 6. Draft slides are ready; awaiting final financial figures.\n"
                    "- **Review and sign renewal with CloudStack** — Owner: COO — Due: June 5.\n"
                    "- **Resolve payroll integration issue** — Owner: Finance — Due: June 4. Affecting remote contractors.\n\n"
                    "## Medium/Low Priorities\n"
                    "- **Harmon Group NDA** — Legal is following up (Due June 7).\n"
                    "- **Approve updated travel policy draft** — HR Director (Due June 9).\n"
                    "- **SOC 2 Audit checklist** — IT Lead (Due June 10).\n\n"
                    "## Schedule Reminders\n"
                    "- Leadership sync is scheduled for **Friday, June 5 at 2:00 PM**.\n"
                    "- All-hands meeting is scheduled for **Thursday, June 11 at 10:00 AM**."
                )
            if "proposal" in prompt_lower or "cloudstack" in prompt_lower or "vendor" in prompt_lower:
                return (
                    "# Apex Corp — Vendor Proposal Review: CloudStack Renewal\n\n"
                    "I have reviewed the CloudStack renewal proposal and flagged the following compliance issues:\n\n"
                    "## 1. Compliance Conflicts & Risks\n"
                    "- **Data Residency (Section 4.2):** CloudStack proposes moving backup storage to the EU-West region. This conflicts with Section 3 of our Procurement Policy, which strictly mandates US-only data residency unless a formal exception is approved by a VP and General Counsel.\n"
                    "- **Termination Notice (Section 7.1):** They propose extending the notice window from 30 days to 90 days. This restricts our operational agility.\n"
                    "- **SLA Penalty Cap (Section 9):** The penalty cap is proposed to be reduced from 15% to 10% of monthly fees.\n\n"
                    "## 2. Pricing Impact\n"
                    "- Proposed total is **$148,000/yr** (a 4.2% increase from the current $142,000/yr). Base hosting increased by 9.1%, offset slightly by decreases in backup and support costs.\n\n"
                    "## 3. Recommended Actions\n"
                    "1. Instruct CloudStack to maintain backup storage in a US-based region to comply with our policies.\n"
                    "2. Negotiate the termination notice down to 60 days as a middle ground.\n"
                    "3. Obtain CEO + CFO approval prior to execution, as the contract value exceeds our $50,000 threshold (Procurement Policy Section 2)."
                )
            return (
                "# Apex Corp — Executive Desk\n\n"
                "I am ready to assist with executive coordination, priority tracking, meeting summaries, and document drafting.\n"
                "Please let me know if you would like me to summarize Q2 board priorities or review the CloudStack vendor proposal."
            )

        # Check for apex-knowledge-desk
        if workflow_name == "apex-knowledge-desk":
            prompt_lower = (prompt or "").lower()
            if "travel" in prompt_lower or "reimbursement" in prompt_lower or "expense" in prompt_lower:
                return (
                    "# Apex Corp — Knowledge Desk\n\n"
                    "Based on our Travel and Expense Reimbursement Policy (effective Jan 1, 2026), here are the guidelines:\n\n"
                    "## 1. Pre-Approval Requirements\n"
                    "- **Domestic travel < $500:** Direct manager email approval.\n"
                    "- **Domestic travel $500–$2,000:** Manager + Finance approval.\n"
                    "- **Domestic travel > $2,000:** VP approval.\n"
                    "- **International travel:** VP + CFO approval.\n\n"
                    "## 2. Reimbursement Rules\n"
                    "- **Standard Class:** Economy class is standard. Upgrades require VP approval.\n"
                    "- **Per Diem Rates:** $75/day domestic, $100/day international.\n"
                    "- **Receipts:** Required for all expenses over $25. Must be submitted via Expensify within 30 days of travel.\n"
                    "- **Meals:** Team meals are covered up to $60/person with an attendee list and business purpose."
                )
            if "nda" in prompt_lower or "sign" in prompt_lower or "authority" in prompt_lower or "contract" in prompt_lower:
                return (
                    "# Apex Corp — NDA & Contract signing guidelines\n\n"
                    "Here are the signing authority rules according to the NDA and Contract Signing Policy (effective March 1, 2026):\n\n"
                    "## 1. Signing Authority Thresholds\n"
                    "- **Mutual NDA (standard template):** Department Director or above.\n"
                    "- **One-way NDA (Apex disclosing):** VP or above.\n"
                    "- **One-way NDA (vendor disclosing):** Director or above (after legal review).\n"
                    "- **Vendor Contract < $10,000:** Department Director + Finance.\n"
                    "- **Vendor Contract $10,000–$50,000:** VP + CFO.\n"
                    "- **Vendor Contract > $50,000:** CEO + CFO.\n\n"
                    "## 2. Legal Review Requirements\n"
                    "- Required if there are any deviations from standard company templates, limitation of liability modifications, data sharing, or agreements exceeding 24 months."
                )
            return (
                "# Apex Corp — Knowledge Desk\n\n"
                "I can answer questions regarding company policy and internal documentation.\n"
                "Ask me about our NDA signing authority rules or travel reimbursement pre-approval thresholds."
            )

        # Check for meridian-studio-desk
        if workflow_name == "meridian-studio-desk":
            prompt_lower = (prompt or "").lower()
            if "brief" in prompt_lower or "harlow" in prompt_lower or "scope" in prompt_lower:
                return (
                    "# Meridian Creative — Studio Desk\n\n"
                    "Here is the project scope proposal drafted from the Harlow & Partners brand refresh brief:\n\n"
                    "## 1. Project Overview\n"
                    "- **Client:** Harlow & Partners\n"
                    "- **Objective:** Full brand refresh and visual identity modernization.\n\n"
                    "## 2. Scope of Deliverables\n"
                    "- **Visual Identity:** 3 distinct logo concepts, typography system, color palette.\n"
                    "- **Brand Guidelines:** 15-page brand guidelines document (digital PDF).\n"
                    "- **Webflow Website:** Setup, 5 pages (Home, About, Services, Case Studies, Contact), responsive design, basic SEO.\n\n"
                    "## 3. Timeline & Phases\n"
                    "- Phase 1: Research & Visual Exploration (Weeks 1-2)\n"
                    "- Phase 2: Logo Design & Style Boards (Weeks 3-4)\n"
                    "- Phase 3: Website Layout & Webflow Build (Weeks 5-6)\n\n"
                    "## 4. Revisions & Billing\n"
                    "- Standard billing applies: 50% deposit before kickoff, 25% mid-project, 25% upon final launch approval. Revisions are limited to 3 rounds per our studio policy."
                )
            if "project" in prompt_lower or "active" in prompt_lower or "creep" in prompt_lower:
                return (
                    "# Meridian Creative — Active Projects Summary\n\n"
                    "Here is the status of active studio projects and potential scope risk analysis:\n\n"
                    "## 1. Harlow Brand Refresh\n"
                    "- **Status:** Kickoff pending deposit invoice payment. Scope is capped at 3 revision rounds.\n\n"
                    "## 2. Zenith Website\n"
                    "- **Status:** Phase 3 (Webflow build). Currently at 2 of 3 revision rounds. Risk of scope creep is medium due to client requesting custom illustrations not in the original contract.\n\n"
                    "## 3. Eclipse Campaign\n"
                    "- **Status:** Complete. Final assets delivered. Awaiting final payment confirmation prior to archiving source files."
                )
            return (
                "# Meridian Creative — Studio Desk\n\n"
                "Welcome to the Meridian Creative Studio Desk. I can help review client briefs, compile project scopes, and track project status."
            )

        # Check for meridian-contracts-desk
        if workflow_name == "meridian-contracts-desk":
            prompt_lower = (prompt or "").lower()
            if "payment" in prompt_lower or "billing" in prompt_lower or "milestone" in prompt_lower or "revisions" in prompt_lower:
                return (
                    "# Meridian Creative — Billing & Payment Guidelines\n\n"
                    "According to our Billing and Payment Policy and Revision rules:\n\n"
                    "## 1. Payment Schedule\n"
                    "- **50% Deposit:** Due upon signing, before kickoff.\n"
                    "- **25% Mid-Project Milestone:** Due upon visual identity and concept presentation.\n"
                    "- **25% Final milestone:** Due upon final approvals, before files are transferred or website is launched.\n"
                    "- Standard payment terms are Net 30 for all invoices.\n\n"
                    "## 2. Revisions Cap\n"
                    "- Standard client agreement includes up to **3 rounds of revisions**.\n"
                    "- Additional revisions are billed as out-of-scope work at our standard rate of **$150/hour**.\n\n"
                    "## 3. Late Payments\n"
                    "- Late invoices incur a **1.5% fee per month** after the Net 30 due date."
                )
            if "ip" in prompt_lower or "intellectual" in prompt_lower or "ownership" in prompt_lower or "transfer" in prompt_lower:
                return (
                    "# Meridian Creative — IP & Deliverables Guidelines\n\n"
                    "According to our Intellectual Property (IP) and Deliverables Policy:\n\n"
                    "## 1. Transfer of Ownership\n"
                    "- Intellectual property ownership of all final designs, code, and source files is transferred to the client **only upon final payment received in full**.\n"
                    "- No files may be transferred, launched, or hosted on client-facing servers until the final 25% milestone invoice is cleared.\n\n"
                    "## 2. Working Files & Archives\n"
                    "- Working files (Figma, raw design files, source assets) remain the property of the studio. Standard deliverables include only optimized assets (PDF, SVG, packaged fonts, Webflow transfer) unless working files are specifically purchased under a separate contract rider."
                )
            return (
                "# Meridian Creative — Contracts Desk\n\n"
                "I can verify payment milestones, revision boundaries, and IP transfer terms from our billing and IP policies."
            )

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

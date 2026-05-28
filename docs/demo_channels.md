# Default Business Demo Channels

These default business channels represent the marketing and capability demonstration layer of `clawd_business_suite`. They showcase how specialist agents can process complex business workflows securely, using synthetic mock-first operations by default, or live-routing to Google's Antigravity CLI (`agy`) when fully configured.

---

## 1. `#executive-assistant`
*   **Prompt:** `@agy review my email alerts, flag calendar conflicts, and prepare follow-up drafts.`
*   **Specialist Agents:** `email-agent`, `calendar-agent`, `reminder-agent`
*   **Outcome:** 
    - Lists today's schedule and details appointments.
    - Identifies a critical double-booking conflict (e.g., Product Architecture Review vs. Partner Growth Sync).
    - Outputs a draft response to reschedule the conflict.
*   **Business Value:** Saves executive time, prevents missed commitments, and automates daily coordination.

### 60-Second Video Script:
*   **0:00-0:10** *Visual: Start on Rocket.Chat interface.* "Meet the Executive Assistant channel. This demonstrates how organizational founders and managers can automate calendar, email, and reminder triage in a single room."
*   **0:10-0:20** *Visual: Show examples/executive_assistant/input.json.* "Here's our daily digest input: a list of today's schedule, an raw calendar alert, and an email conflict."
*   **0:20-0:35** *Visual: Terminal execution.* "We run the showcase demo command: `python daemon/main.py --demo executive_assistant`."
*   **0:35-0:50** *Visual: Open examples/executive_assistant/output.md.* "In seconds, our agents have parsed the agenda, isolated the double-booking conflict, and drafted an immediate response to reschedule the partner meeting."
*   **0:50-1:00** *Visual: Back to main README.* "This showcases modular workflow coordination. Under live testing, this loops directly to our private agent backends."

---

## 2. `#contract-desk`
*   **Prompt:** `@agy perform a first-pass review of the uploaded contract, highlight key liabilities, and flag missing clauses.`
*   **Specialist Agents:** `contract-agent`, `policy-agent`, `redflag-agent`
*   **Outcome:** 
    - Summarizes a Software Services Agreement between Acme Corp & CloudSystems LLC.
    - Identifies critical payment and NDA clauses.
    - Highlights red-flag risks (e.g., unlimited liability for service interruptions and auto-renewals).
*   **Business Value:** Speeds up contract review cycles, flags hidden liabilities, and standardizes risk assessment.

### 60-Second Video Script:
*   **0:00-0:10** *Visual: Start on Rocket.Chat room `#contract-desk`.* "This is the Contract Desk channel. It shows how legal and operations teams can perform automated first-pass contract reviews."
*   **0:10-0:25** *Visual: Show examples/contract_desk/input.json.* "Our input represents a services agreement with key clauses, indemnity terms, and auto-renewal rules."
*   **0:25-0:40** *Visual: Terminal execution.* "We run our contract desk demo command: `python daemon/main.py --demo contract_desk`."
*   **0:40-0:55** *Visual: Open examples/contract_desk/output.md.* "Our red-flag agents immediately isolate critical payment terms, NDAs, and flag the major risk: unlimited liability for service interruptions. This saves hours of legal triage."
*   **0:55-1:00** *Visual: Close on code structure.* "A clean, isolated showcase of safe contract intelligence."

---

## 3. `#inventory-ops`
*   **Prompt:** `@agy review the warehouse stock level files, identify discrepancies, and recommend reorder points.`
*   **Specialist Agents:** `inventory-agent`, `spreadsheet-agent`, `forecast-agent`
*   **Outcome:** 
    - Ingests overall warehouse metrics and details active SKU stock.
    - Identifies critical stockout items below the safety threshold (e.g. SKU-99042, SKU-10488).
    - Recommends proactive reorder points to prevent shipping delays.
*   **Business Value:** Operational visibility, automated stockout prevention, and zero-spreadsheet overhead.

### 60-Second Video Script:
*   **0:00-0:10** *Visual: Rocket.Chat `#inventory-ops`.* "Welcome to the Inventory Ops channel, designed for e-commerce and physical stockroom logistics."
*   **0:10-0:25** *Visual: Show examples/inventory_ops/input.json.* "Here is our warehouse payload: a list of total SKUs, active stock counts, and threshold configurations."
*   **0:25-0:40** *Visual: Terminal execution.* "We trigger the showcase command: `python daemon/main.py --demo inventory_ops`."
*   **0:40-0:55** *Visual: Open examples/inventory_ops/output.md.* "The system immediately compiles a high-priority inventory report, flagging SKU stockouts and reorder alerts before shipment pipelines are blocked."
*   **0:55-1:00** *Visual: Back to README.* "Operational inventory intelligence made simple."

---

## 4. `#knowledge-desk`
*   **Prompt:** `@agy search all documents and folders, resolve this research query, and provide precise citations.`
*   **Specialist Agents:** `search-agent`, `document-agent`, `reasoning-agent`
*   **Outcome:** 
    - Ingests compliance research queries (e.g., HIPAA data encryption obligations).
    - Outputs a precise executive answer detailing encryption requirements.
    - Cites specific compliance documents and local security guides (e.g., HIPAA-Compliance-Guide.pdf).
*   **Business Value:** Ingestion of messy local data rooms into a centralized cited internal answer engine.

---

## 5. `#signal-watch`
*   **Prompt:** `@agy scan raw competitor and market news alerts, filter high-priority opportunities, and compile an early-warning feed.`
*   **Specialist Agents:** `news-agent`, `scraper-agent`, `alert-agent`
*   **Outcome:** 
    - Triages inbound Bloomberg and Reuters alerts (e.g., competitor acquisition, federal AI privacy changes).
    - Compiles a clean, grouped signal watch feed.
    - Formulates recommended strategic action plans.
*   **Business Value:** Preempts market changes, tracks competitor moves, and delivers high-signal feeds.

---

## 6. `#decision-lab`
*   **Prompt:** `@agy analyze the finance constraints, deadlines, and project milestones across multiple files, and render a complete budget projection.`
*   **Specialist Agents:** `calc-agent`, `finance-agent`, `constraint-agent`
*   **Outcome:** 
    - Checks staffing, servers, and budget constraints across files.
    - Flags feasibility issues (e.g. Developer Hours limit exceeded).
    - Proposes structural optimizations to return the project to budget feasibility.
*   **Business Value:** Financial and operational planning driven by automated constraint analysis.

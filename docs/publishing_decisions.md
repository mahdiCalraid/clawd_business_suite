# Publishing Decisions

This ledger records every removal, stub, simplification, or sanitization choice that materially changed the public showcase. Category numbers follow the internal planning model:

- `1`: include as-is or near-as-is
- `3`: include sanitized, example-backed, or mock-backed
- `4`: remove, replace, or stub because the private implementation is part of the moat

| Public path or decision | Category | Action | Reason | Private equivalent or source concept | Status |
|---|---|---|---|---|---|
| `docker-compose.yml` Rocket.Chat, MongoDB, NATS | 1 | Included | Core architecture is safe to show and needed for a real demo. | RC infrastructure stack | Included |
| Cloudflare and domain-specific ingress | 4 | Removed | Public repo cannot ship private domains or network topology. | Private ingress configuration | Removed |
| `infra/monitoring/*` | 1 | Included | Monitoring surface is showcase-worthy and generic. | Monitoring stack | Included |
| `infra/deploy.sh` | 3 | Included sanitized | Keeps health checks and startup shape while removing private deployment hooks. | Private deploy scripts | Included |
| `infra/cleanup_hook.py` | 4 | Stubbed | Cleanup heuristics are proprietary. | `rc_cleanup.py` | Stubbed |
| `daemon/core/orchestrator.py` advanced routing | 4 | Stubbed | Production dispatch and selection logic are part of the moat. | Private orchestrator routing | Stubbed |
| `daemon/core/orchestrator.py` public message path | 3 | Replaced | Needed so the public Rocket.Chat loop is actually wired. | Private router entrypoint | Included |
| `daemon/core/context.py` | 4 | Stubbed | Deep prompt assembly and retrieval rules stay private. | Private context engine | Stubbed |
| `daemon/core/models.py` fuzzy matching | 4 | Simplified | Public repo uses exact-match aliases only. | Private model resolution heuristics | Simplified |
| `daemon/core/parser.py` | 3 | Included | Agent mention parsing is generic and safe. | Message parser | Included |
| `daemon/core/resolver.py` | 3 | Included | Matter-to-room mapping is part of the public contract. | Matter resolver | Included |
| `daemon/core/matter.py` | 3 | Included | ACLI-style state contract is useful to demonstrate. | Matter state manager | Included |
| `daemon/rc/client.py` | 3 | Included | Thin Rocket.Chat integration is safe and useful. | RC API wrapper | Included |
| `daemon/rc/credentials.py` | 3 | Included | Saves demo credentials outside the repo and supports explicit cleanup. | Local credential helper | Included |
| `daemon/rc/poller.py` | 3 | Included | Public stack needs a minimal polling loop with bot-username checks and error resilience. | RC channel poller | Included |
| `daemon/adapters/mock.py` | 3 | Included | Mock adapter expanded for 6 channels enables zero-key offline demos. | Real agent adapters | Included |
| `daemon/adapters/agy.py` | 3 | Included | Sanitized copy of the private AGY adapter, expanding config capabilities. | Real AGY adapter | Included |
| Real adapters such as private `agy.py` with tmux | 4 | Removed | TMUX automated runtime and local workstation session paths stay private. | Private tmux agy runtime | Removed |
| `todoist_contacts.py` and personal productivity hooks | 4 | Removed | Personal integrations are outside public scope. | Private personal adapters | Removed |
| Incident-management flows | 4 | Removed | Operational playbooks and incident handling stay private. | `incident.py` and related flows | Removed |
| `daemon/readers/json_payload.py` | 3 | Added | Keeps sample payload loading explicit and easy to understand. | Reader utilities | Included |
| `scripts/provision_rc.py` | 3 | Added | Zero-dependency provisioner created using urllib to enable simple, robust bootstrap. | Private provisioner | Included |
| `examples/executive_assistant/*` | 3 | Included sanitized | Daily agenda sample payload and parsed metadata. | Real customer workspace | Included |
| `examples/contract_desk/*` | 3 | Included sanitized | Contract triage sample payload and review red-flags. | Real customer workspace | Included |
| `examples/inventory_ops/*` | 3 | Included sanitized | Stockroom metrics sample payload and reorder alerts. | Real customer workspace | Included |
| `examples/knowledge_desk/*` | 3 | Included sanitized | Research query sample payload and cited documents. | Real customer workspace | Included |
| `examples/signal_watch/*` | 3 | Included sanitized | Competitor alerts sample payload and strategic plans. | Real customer workspace | Included |
| `examples/decision_lab/*` | 3 | Included sanitized | Budget constraints sample payload and recommendations. | Real customer workspace | Included |
| `examples/matters.example.json` | 3 | Included sanitized | Maps the 6 default channels to their demo directories. | Real matters registry | Included |
| Runtime logs, lock files, local settings, scratch data | 4 | Excluded | Public repo should not ship mutable runtime state. | `*.log`, `*.pid`, `*.lock`, local settings, scratch | Excluded |
| Personal paths and usernames | 4 | Sanitized | Local workstation paths and personal names must never appear in the public tree. | Private workstation paths | Removed |
| Production domains and hostnames | 4 | Sanitized | Replaced with generic localhost or example hosts. | Private domains | Removed |
| `README.md` trust boundary explanation | 3 | Expanded | Needed so omissions read as deliberate security choices, not gaps. | Private sales narrative | Included |
| `docs/demo_channels.md` timed scripts | 3 | Added | Timed 60-second video recording scripts. | Internal demo script notes | Included |
| `docs/security_and_privacy.md` | 3 | Added | Explicit privacy boundary statement. | Internal security positioning | Included |
| `docs/security_scan_results.md` | 3 | Added | Recorded automated scanner outcomes. | Internal publish gate evidence | Included |
| `docs/publish_checklist.md` | 3 | Added | Explicit launch checklist with current status. | Internal release checklist | Included |
| `docs/architecture.md` | 3 | Added | Explains the public stack clearly with visual diagrams. | Internal architecture notes | Included |
| `docs/deployment.md` | 3 | Added | Replaces private proxy/deploy assumptions with generic guidance. | Private deploy runbooks | Included |
| `LICENSE` | 1 | Replaced | AGPL-3.0 for the codebase so the repo is open source while preserving network copyleft. | License choice | Included |
| `TRADEMARKS.md` | 3 | Added | Reserves brand usage outside the software license. | Separate trademark policy | Included |
| `CONTRIBUTING.md` | 3 | Added | Defines publish-safe contribution rules and DCO-style sign-off. | Public contribution policy | Included |
| `install.sh` | 3 | Added | Shell script checking requirements, bootstrap and compose up. | None | Included |

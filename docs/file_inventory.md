# File Inventory

This appendix preserves the file-level publishing inventory for the public showcase repo (`clawd_business_suite`).

| Path | Category | Essentiality | Action | Notes |
|---|---|---|---|---|
| `docker-compose.yml` | 1 | A | Include | Sanitized infra stack with optional demo profile. |
| `Dockerfile` | 1 | A | Include | Builds the public daemon container. |
| `requirements.txt` | 1 | A | Include | Minimal Python dependency set. |
| `README.md` | 3 | A | Expand | Public positioning, setup, and trust boundaries. |
| `LICENSE` | 1 | A | Include | GNU AGPL-3.0 license text for the codebase. |
| `TRADEMARKS.md` | 3 | B | Add | Separate brand and name usage policy. |
| `CONTRIBUTING.md` | 3 | B | Add | Contribution and sign-off rules. |
| `install.sh` | 3 | A | Include | LocalTECHNICAL-user shell bootstrap and startup helper. |
| `infra/deploy.sh` | 3 | A | Include sanitized | Generic startup and health-check helper. |
| `infra/cleanup_hook.py` | 4 | B | Stub | Replaces private cleanup logic. |
| `infra/monitoring/prometheus/prometheus.yml` | 1 | B | Include | Public monitoring configuration. |
| `infra/monitoring/prometheus/file_sd_configs/*` | 1 | B | Include | Static scrape-target examples. |
| `infra/monitoring/loki/config.yaml` | 1 | B | Include | Public logging configuration. |
| `infra/monitoring/opentelemetry/config.yaml` | 1 | B | Include | Telemetry collector configuration. |
| `infra/monitoring/grafana/provisioning/**/*` | 1 | B | Include | Datasource and dashboard provisioning. |
| `infra/monitoring/grafana/dashboards/imported/**/*` | 1 | B | Include | Generic imported dashboards. |
| `daemon/main.py` | 3 | A | Include sanitized | Runs file demos and the public Rocket.Chat polling path. |
| `daemon/adapters/base.py` | 3 | A | Include | Adapter contract. |
| `daemon/adapters/mock.py` | 3 | A | Include | Mock-first public demo adapter, expanded for 6 default channels. |
| `daemon/adapters/agy.py` | 3 | A | Include | Sanitized and parameterized Antigravity CLI (AGY) adapter. |
| `daemon/core/orchestrator.py` | 4 | A | Stub and replace | Public path kept simple; private routing stays out. |
| `daemon/core/context.py` | 4 | A | Stub | Context builder intentionally shallow. |
| `daemon/core/matter.py` | 3 | A | Include | Demonstrates ACLI-style matter state. |
| `daemon/core/models.py` | 4 | B | Simplify | Exact-match model catalog only, with AGY support. |
| `daemon/core/parser.py` | 3 | B | Include | Agent mention parsing. |
| `daemon/core/registry.py` | 3 | B | Include | In-memory run registry. |
| `daemon/core/resolver.py` | 3 | B | Include | Maps channels and room IDs to matters. |
| `daemon/core/transcript.py` | 3 | C | Include | Transcript helper surface. |
| `daemon/rc/client.py` | 3 | A | Include | Thin Rocket.Chat API wrapper. |
| `daemon/rc/credentials.py` | 3 | B | Include | Local credential bootstrap and cleanup helper. |
| `daemon/rc/poller.py` | 3 | A | Include | Simple channel poller with exception safety and bot identity. |
| `daemon/readers/json_payload.py` | 3 | B | Include | Shared safe JSON payload loader. |
| `scripts/provision_rc.py` | 3 | A | Add | Zero-dependency Rocket.Chat bot and room provisioner. |
| `examples/matters.example.json` | 3 | A | Include sanitized | Registry for the six default business channels. |
| `examples/executive_assistant/input.json` | 3 | A | Include sanitized | Daily agenda sample payload. |
| `examples/executive_assistant/output.md` | 3 | A | Include generated | Showcase output markdown. |
| `examples/executive_assistant/transcript.json` | 3 | B | Include generated | Mock session trace. |
| `examples/executive_assistant/acli/matter.json` | 3 | B | Include sanitized | Matter state. |
| `examples/executive_assistant/acli/sessions.json` | 3 | B | Include sanitized | Session state. |
| `examples/executive_assistant/acli/acli_settings.json` | 3 | B | Include sanitized | Settings. |
| `examples/contract_desk/input.json` | 3 | A | Include sanitized | Contract sample payload. |
| `examples/contract_desk/output.md` | 3 | A | Include generated | Showcase output markdown. |
| `examples/contract_desk/transcript.json` | 3 | B | Include generated | Mock session trace. |
| `examples/contract_desk/acli/matter.json` | 3 | B | Include sanitized | Matter state. |
| `examples/contract_desk/acli/sessions.json` | 3 | B | Include sanitized | Session state. |
| `examples/contract_desk/acli/acli_settings.json` | 3 | B | Include sanitized | Settings. |
| `examples/inventory_ops/input.json` | 3 | A | Include sanitized | Inventory metrics payload. |
| `examples/inventory_ops/output.md` | 3 | A | Include generated | Showcase output markdown. |
| `examples/inventory_ops/transcript.json` | 3 | B | Include generated | Mock session trace. |
| `examples/inventory_ops/acli/matter.json` | 3 | B | Include sanitized | Matter state. |
| `examples/inventory_ops/acli/sessions.json` | 3 | B | Include sanitized | Session state. |
| `examples/inventory_ops/acli/acli_settings.json` | 3 | B | Include sanitized | Settings. |
| `examples/knowledge_desk/input.json` | 3 | A | Include sanitized | Research query payload. |
| `examples/knowledge_desk/output.md` | 3 | A | Include generated | Showcase output markdown. |
| `examples/knowledge_desk/transcript.json` | 3 | B | Include generated | Mock session trace. |
| `examples/knowledge_desk/acli/matter.json` | 3 | B | Include sanitized | Matter state. |
| `examples/knowledge_desk/acli/sessions.json` | 3 | B | Include sanitized | Session state. |
| `examples/knowledge_desk/acli/acli_settings.json` | 3 | B | Include sanitized | Settings. |
| `examples/signal_watch/input.json` | 3 | A | Include sanitized | News signal payload. |
| `examples/signal_watch/output.md` | 3 | A | Include generated | Showcase output markdown. |
| `examples/signal_watch/transcript.json` | 3 | B | Include generated | Mock session trace. |
| `examples/signal_watch/acli/matter.json` | 3 | B | Include sanitized | Matter state. |
| `examples/signal_watch/acli/sessions.json` | 3 | B | Include sanitized | Session state. |
| `examples/signal_watch/acli/acli_settings.json` | 3 | B | Include sanitized | Settings. |
| `examples/decision_lab/input.json` | 3 | A | Include sanitized | Strategy constraint payload. |
| `examples/decision_lab/output.md` | 3 | A | Include generated | Showcase output markdown. |
| `examples/decision_lab/transcript.json` | 3 | B | Include generated | Mock session trace. |
| `examples/decision_lab/acli/matter.json` | 3 | B | Include sanitized | Matter state. |
| `examples/decision_lab/acli/sessions.json` | 3 | B | Include sanitized | Session state. |
| `examples/decision_lab/acli/acli_settings.json` | 3 | B | Include sanitized | Settings. |
| `docs/publishing_decisions.md` | 3 | A | Expand | Publish-surface decisions ledger. |
| `docs/file_inventory.md` | 3 | A | Expand | Complete file inventory ledger. |
| `docs/demo_channels.md` | 3 | A | Expand | Narrated business workflows and recording scripts. |
| `docs/architecture.md` | 3 | A | Add | Visual and structural architecture walkthrough. |
| `docs/deployment.md` | 3 | B | Add | Proxy and local deployment guidelines. |
| `docs/security_and_privacy.md` | 3 | A | Add | Trust boundary and privacy guidelines. |
| `docs/security_scan_results.md` | 3 | A | Add | Automated gitleaks and trufflehog outputs. |
| `docs/publish_checklist.md` | 3 | A | Add | Phase 8 gate criteria. |

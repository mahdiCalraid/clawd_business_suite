# Clawd Business Suite

Copyright (C) 2026 Ed and contributors.

`clawd_business_suite` is a clean-room public showcase of a Rocket.Chat based multi-agent workflow system. It is designed around four priorities, in order:

1. The system must run and demonstrate the intended operator flow.
2. The public repo must be safe to publish, with personal information and proprietary logic removed.
3. The surface area must stay versatile without becoming hard to understand.
4. The repo should still sell the product through polished demo channels and documentation.

Public GitHub repository: `https://github.com/mahdiCalraid/clawd_business_suite`

SSH clone URL: `git@github.com:mahdiCalraid/clawd_business_suite.git`

## Architecture Snapshot

```mermaid
flowchart LR
    RC[Rocket.Chat room] --> Poller[ChannelPoller]
    Poller --> Client[RocketChatClient]
    Poller --> Resolver[MatterResolver]
    Resolver --> State[MatterState]
    Poller --> Orch[Orchestrator]
    Orch --> Context[build_public_context]
    Orch --> Adapter[MockAdapter]
    Orch --> Artifacts[output.md / transcript.json / routing_log.jsonl]
    Mongo[(MongoDB)] --> RC
    Nats[(NATS)] --> RC
    Prom[Prometheus / Loki / Grafana] --> RC
```

## What This Repository Includes

- A sanitized Rocket.Chat infrastructure stack with MongoDB, NATS, and monitoring.
- A simplified ACLI-style daemon with a public orchestration boundary.
- Six default runnable business channels:
  - `executive_assistant`
  - `contract_desk`
  - `inventory_ops`
  - `knowledge_desk`
  - `signal_watch`
  - `decision_lab`
- AGY-first workflows with a graceful, seamless local mock fallback that runs out-of-the-box.


## What Stays Private

- Production routing heuristics and agent-selection logic.
- Deep context assembly, proprietary prompt libraries, and private incident flows.
- Cleanup algorithms, security boundaries, and client-specific adapters.
- Real customer data, personal paths, credentials, and runtime state.

This is intentional. The repo is a showcase of architecture and execution quality, not a raw export of the private production system.

## License

The code in this repository is open source under the GNU Affero General Public License v3.0 in [LICENSE](LICENSE).

That means the repo is available for commercial and non-commercial use, but modified networked deployments must also make their corresponding source available under the same license. If you want to embed, relicense, or run a closed-source hosted version, contact the maintainer for a separate commercial license.

The software license does not grant trademark rights. Product names, logos, and brand assets remain subject to [TRADEMARKS.md](TRADEMARKS.md).

## Quick Start

Create local config and boot the stack:

```bash
./install.sh
```

`install.sh` creates a local `.env` from `.env.example`, generates local Rocket.Chat passwords if the placeholders are still present, provisions the default channels, and saves bot credentials outside the repo for later live-room runs.

To enable real AGY responses, add either `GEMINI_API_KEY=` or `GOOGLE_API_KEY=` to your local `.env`. Without a Gemini key, the showcase falls back to the mock adapter.

Run the file-backed demos:

```bash
python daemon/main.py --demo-all
```

Force the local mock adapter with this command even if Antigravity is installed.

```bash
ACLI_DEFAULT_AGENT=mock python daemon/main.py --demo-all
```

The CLI reports which adapter ran and whether it reported success. When an adapter reports a failure, the CLI points to its transcript, continues with the remaining demos, and exits with status 1. Each workflow's `acli/routing_log.jsonl` records the requested agent, the actual adapter, and any available session ID and model. An adapter's success status records execution only. Review `output.md` for the result.

Bring up the infrastructure stack:

```bash
docker compose up -d rocketchat mongodb mongodb-init nats prometheus loki grafana
```

Run the optional demo container profile:

```bash
docker compose --profile demo up acli-daemon
```

`.env` stays local and is already ignored by Git. The daemon loads it automatically, so you do not need to `source` it manually before running `python daemon/main.py`.

## Give a workflow project context

List the reference files in the workflow's `acli/matter.json`. Paths are relative to that workflow's `context/` directory. The Inventory Ops example ships with a sample shipment checklist.

```json
{"context_files": ["shipment-checklist.md"]}
```

The daemon reads only the listed UTF-8 Markdown or text references, up to four files at 8 KiB each, and labels them by relative path in the prompt. The routing log records the source paths. Invalid entries stop the run before adapter execution. With the mock adapter you can inspect the assembled prompt in `transcript.json` while the demo renders its scripted response.

Only list files you are willing to send to the configured model provider. A live adapter receives their contents as part of its prompt. The local mock runs without a provider.

## Rocket.Chat Credentials

For local testing, use the built-in credential helper instead of hardcoding secrets into the repo:

```bash
python daemon/main.py --configure-rc
```

This writes a local credential file outside the repository at:

```bash
python daemon/main.py --show-rc-credentials-path
```

To remove saved credentials cleanly:

```bash
python daemon/main.py --clear-rc-credentials
```

Environment variables still work and override the saved file when set.

## Rocket.Chat Demo Binding

The public daemon now includes a safe Rocket.Chat polling path for the default business channels. After creating a demo bot user in Rocket.Chat, you can point the daemon at one room:

```bash
python daemon/main.py --listen-room executive-assistant --listen-once
```

Or keep it running:

```bash
python daemon/main.py --listen-room executive-assistant --poll-interval 5
```

This path is intentionally simple. It proves the public stack can accept a room message, resolve the mapped matter, route to the AGY adapter (or fall back gracefully to the mock adapter if the Antigravity CLI is not installed), and post a response back into Rocket.Chat. The advanced routing logic used in production remains private.

Each matter can declare one `default_responder` that replies without an `@mention`. Any other agent in the room must be explicitly mentioned.

## Demo Channels

Each example folder contains:

- `input.json`: sanitized sample payload
- `output.md`: rendered result
- `transcript.json`: adapter transcript
- `acli/`: example matter state contract

The channel narratives and 60-second recording scripts live in [docs/demo_channels.md](docs/demo_channels.md).

## Documentation

- [docs/architecture.md](docs/architecture.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TRADEMARKS.md](TRADEMARKS.md)
- [docs/deployment.md](docs/deployment.md)
- [docs/open_source_introduction.md](docs/open_source_introduction.md)
- [docs/security_and_privacy.md](docs/security_and_privacy.md)
- [docs/security_scan_results.md](docs/security_scan_results.md)
- [docs/publish_checklist.md](docs/publish_checklist.md)
- [docs/publishing_decisions.md](docs/publishing_decisions.md)
- [docs/file_inventory.md](docs/file_inventory.md)
- [docs/demo_channels.md](docs/demo_channels.md)

## Publish Readiness Notes

Phase 4 is code-and-demo complete when:

- `python daemon/main.py --demo-all` renders all six outputs.
- `python daemon/main.py --listen-room <demo-room> --listen-once` is available for Rocket.Chat message handling.
- The repo stays free of personal paths and real credentials.
- The docs clearly explain what is public, what is private, and how to record the demos.

Secret scanners, final deployment testing, and publish gates remain part of the later hardening phases.

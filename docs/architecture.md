# Architecture

`clawd_business_suite` ships the public architecture and leaves the private moat behind the orchestration boundary.

## Public Stack

```mermaid
flowchart TD
    Room[Rocket.Chat room] --> Main[daemon/main.py]
    Main --> Poller[ChannelPoller]
    Poller --> Client[RocketChatClient]
    Main --> Resolver[MatterResolver]
    Resolver --> Matter[MatterState]
    Main --> Orch[Orchestrator]
    Orch --> Context[build_public_context()]
    Orch --> Mock[MockAdapter]
    Orch --> Files[output.md<br/>transcript.json<br/>routing_log.jsonl]
    Mongo[(MongoDB)] <--> RC[Rocket.Chat]
    Nats[(NATS)] <--> RC
    Prom[Prometheus / Loki / Grafana] --> RC
```

## Layer Model

1. Infrastructure layer: Rocket.Chat, MongoDB, NATS, and monitoring come up through `docker-compose.yml`.
2. Integration layer: `daemon/rc/client.py` and `daemon/rc/poller.py` handle the public API loop.
3. State layer: `MatterResolver` and `MatterState` map rooms to example matters and persist routing artifacts.
4. Orchestration layer: `Orchestrator` builds shallow public context, selects the target agent, and writes outputs.

## Public Boundary

- The public orchestrator accepts a message, resolves the mapped matter, and routes to the mock adapter.
- Each matter can declare one `default_responder` for unmentioned room messages; all other agents require an explicit `@mention`.
- The public context builder only serializes the workflow instruction and sanitized payload.
- The public model catalog uses exact-match aliases only.
- The public listener now suppresses self-replies using the authenticated Rocket.Chat username returned at login.

## Private Boundary

The following capabilities are intentionally not shipped:

- Advanced routing heuristics and multi-agent dispatch policy.
- Proprietary prompt assembly and retrieval logic.
- Production cleanup algorithms and incident-management flows.
- Customer-specific adapters, secrets, and runtime state.

## Why This Split Exists

The repo has two jobs:

1. Show that the team can build a real operations stack around Rocket.Chat and agent orchestration.
2. Avoid leaking the assets that make the private production system commercially valuable.

That is why the infra is real, the demos run, and the orchestration depth is intentionally shallow.

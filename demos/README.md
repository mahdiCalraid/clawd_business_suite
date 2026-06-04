# Demo Gallery

Live business demos showing clawd business suite running inside real business environments.

Each demo is a fully seeded business context: real-looking documents, policies, active work, and AI agents scoped specifically to that business. Visitors log in and experience the system from inside a running business, not a blank sandbox.

---

## Available demos

### Universal Demo — Apex Corp
**URL:** `demo.universal.transition-states.com`
**What it shows:** General-purpose business AI across executive coordination, policy lookup, and document work. The broadest entry point — applies to almost any business type.

| Channel | Purpose |
|---------|---------|
| `#apex-executive-desk` | Executive assistant: priorities, briefings, document review |
| `#apex-knowledge-desk` | Policy lookup and document Q&A |

See [universal_demo/README.md](universal_demo/README.md)

---

### Small Design Firm — Meridian Creative
**URL:** `demo.design-firm.transition-states.com`
**What it shows:** Project-based creative business operations: brief review, scope drafting, contract terms, billing policies, and active project management.

| Channel | Purpose |
|---------|---------|
| `#meridian-studio-desk` | Project coordination and brief review |
| `#meridian-contracts-desk` | Contract terms, revision policy, billing |

See [small_design_firm/README.md](small_design_firm/README.md)

---

## Shared infrastructure

All demos run on a single shared deployment:
- One Rocket.Chat instance
- One MongoDB + NATS stack
- Isolated by RC user accounts, channel membership, and agent content paths
- Each demo has its own visitor credentials and dedicated channels

No demo user can see another demo's channels or files.

---

## Deploying a demo

```bash
# Provision a demo into the shared RC instance
./scripts/deploy_demo.sh universal_demo

# Reset a demo to its baseline state
./scripts/deploy_demo.sh --reset universal_demo
```

The shared platform stack must be running before deploying a demo:
```bash
docker compose up -d
```

---

## Adding a new demo

```bash
# Scaffold a new demo from the general template
python3 scripts/scaffold_demo.py --name "My Business" --business-type "retail operations"
```

Then edit the scaffolded folder under `demos/<slug>/` to add real content.

---

## Structure of each demo folder

```
demos/<slug>/
  manifest.json        — slug, display name, channels, demo users, wow flows
  README.md            — human-facing description and 60-second scenario
  general_files/       — business documents, briefs, active project files
  policy_files/        — internal policies agents can read and cite
  channels/            — channel definitions and agent assignments
  workspace_seed/      — pre-seeded tasks, inbox, and active work state
  agent_profiles/      — per-channel agent instructions and scope limits
```

The `demos/general/` folder is the canonical template for new demos.

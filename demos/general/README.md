# {{display_name}}

**Business type:** {{business_type}}

**Live demo:** `demo.{{slug_dashes}}.transition-states.com`

## What this demo shows

{{description}}

## Channels

| Channel | Purpose |
|---------|---------|
| `#{{slug}}-primary-desk` | {{primary_desk_purpose}} |
| `#{{slug}}-knowledge-desk` | {{knowledge_desk_purpose}} |

## Try it in 60 seconds

{{sixty_second_scenario}}

## Demo credentials

| Role | Username |
|------|----------|
| Visitor | `visitor.{{slug}}` |
| Manager | `manager.{{slug}}` |

Passwords are set at deploy time via `scripts/deploy_demo.sh`.

## Files in this demo

```
general_files/    — business documents, briefs, active work
policy_files/     — internal policies and SOPs agents can read
channels/         — channel definitions and agent assignments
workspace_seed/   — pre-seeded tasks, inbox, notes
agent_profiles/   — per-channel agent instructions and scope
```

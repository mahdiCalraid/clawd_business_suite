# Meridian Creative — Small Design Firm Demo

**Business type:** Small design and branding studio

**Live demo:** `demo.design-firm.transition-states.com`

## What this demo shows

Meridian Creative is a fictional small design studio. This demo shows how clawd business suite supports project-based creative work: managing client briefs, tracking active projects, drafting scopes and contracts, and applying studio policies.

Use this demo when talking to creative agencies, consultancies, or anyone who works in project-based client service.

## Channels

| Channel | Purpose |
|---------|---------|
| `#meridian-studio-desk` | Project coordination: brief review, scope drafting, status tracking |
| `#meridian-contracts-desk` | Contract review, client terms, scope of work, billing policies |

## Try it in 60 seconds

1. Log in as `visitor.meridian`
2. Go to `#meridian-studio-desk`
3. Ask: *"Review the Harlow brief and draft a scope of work with estimated hours"*
4. Watch the agent read the brief and produce a structured scope

Or in `#meridian-contracts-desk`:
- Ask: *"What is our revision policy and how should it be included in the Harlow contract?"*
- Ask: *"Draft a cover email to send with the Harlow contract"*

## Demo credentials

| Role | Username |
|------|----------|
| Visitor | `visitor.meridian` |
| Manager | `manager.meridian` |

Passwords are set at deploy time via `scripts/deploy_demo.sh small_design_firm`.

## Files in this demo

```
general_files/    — client briefs, project summaries, active work
policy_files/     — studio policies: revisions, billing, IP, rush projects
channels/         — channel definitions and agent scoping
workspace_seed/   — active project list, pending items, draft docs
agent_profiles/   — agent instructions for each channel
```

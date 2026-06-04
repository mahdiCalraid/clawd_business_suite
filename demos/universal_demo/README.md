# Apex Corp — Universal Demo

**Business type:** General mid-size business

**Live demo:** `demo.universal.transition-states.com`

## What this demo shows

This is the broadest demo — it applies to almost any business. Apex Corp is a fictional mid-size company with standard business operations: executive coordination, document work, policy lookup, and team communications.

Use this demo when introducing clawd business suite to someone who wants to understand the core capabilities without domain-specific context.

## Channels

| Channel | Purpose |
|---------|---------|
| `#apex-executive-desk` | Executive assistant: briefings, priorities, drafting, scheduling coordination |
| `#apex-knowledge-desk` | Policy lookup and document Q&A grounded in internal files |

## Try it in 60 seconds

1. Log in as `visitor.apex`
2. Go to `#apex-executive-desk`
3. Ask: *"What are this week's top priorities and who owns each one?"*
4. Watch the agent pull from the active work files and produce a grounded briefing

Or in `#apex-knowledge-desk`:
- Ask: *"What is our policy on travel expense reimbursement?"*
- Ask: *"Can we sign an NDA without legal review?"*

## Demo credentials

| Role | Username |
|------|----------|
| Visitor | `visitor.apex` |
| Manager | `manager.apex` |

Passwords are set at deploy time via `scripts/deploy_demo.sh universal_demo`.

## Files in this demo

```
general_files/    — weekly priorities, meeting notes, vendor proposals
policy_files/     — travel policy, NDA policy, procurement rules, HR guidelines
channels/         — channel definitions and agent scoping
workspace_seed/   — active tasks, inbox items, draft documents
agent_profiles/   — agent instructions for each channel
```

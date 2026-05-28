# Security And Privacy

This repository is a sanitized, modular demonstration of the Clawd Business Suite architecture. It is designed to prove engineering capability without exposing private customer data, personal workstation details, or the proprietary heuristics used in production.

## Public Commit Rules

- No real credentials, tokens, usernames, or local machine paths.
- No private customer payloads or runtime logs.
- No production domains, tunnel configuration, or internal network details.
- No proprietary routing heuristics, prompt libraries, or incident playbooks.

## What Is Intentionally Omitted

- Advanced orchestration logic and context assembly.
- Cleanup, trimming, and incident-response algorithms.
- Personal integrations and private adapters.
- Mutable runtime state from the private environments.

## Why This Helps Clients

The omission is deliberate. A public showcase should communicate that the team knows how to build secure systems and protect sensitive assets. The repo demonstrates the stack, workflows, and operator experience while keeping the private production system and client confidentiality intact.

## Remaining Hardening Steps

Before publication, run the planned secret scanners and deployment validation:

```bash
gitleaks detect --source . --no-banner
trufflehog filesystem .
```

Also manually check for:

- local workstation paths such as `/Users/<user>`
- hardcoded IP addresses
- private domains
- real usernames

The recorded output for the current hardening pass lives in [docs/security_scan_results.md](security_scan_results.md).

# Security Scan Results

Recorded on `2026-05-23` from the public showcase workspace.

## Automated Scans

Commands intended by the plan:

```bash
gitleaks detect --source . --no-banner --redact
trufflehog filesystem .
grep -rIn "/Users/<user>" .
grep -rIn "<private-domain-marker>" .
grep -rIn "<legacy-password-marker>" .
grep -rIn -E "[A-Za-z0-9]{32,}" .
```

Results from this hardening pass:

- `gitleaks dir . --no-banner --redact`: clean on the current source tree
- `gitleaks detect --source . --no-banner --redact`: clean on the current source tree; the command reported that no local `.git` history was present in this workspace, so no commit history was scanned here
- `trufflehog filesystem .`: clean; `verified_secrets=0`, `unverified_secrets=0`
- personal workstation path marker search: clean
- private domain marker search: clean
- legacy password marker search: clean
- `grep` high-entropy review: clean in the repo tree

## Manual Review Checklist

- `.env.example`: reviewed; contains placeholders only
- YAML and JSON configs: reviewed for private domains, IPs, and tokens
- Example payloads: reviewed; fake names and fake business data only
- Generated demo artifacts: reviewed; no personal workstation paths or real credentials
- Docs: reviewed; public/private boundary is described explicitly

## Notes

- This file is the Phase 6 evidence ledger for the public repo.
- If `gitleaks` or `trufflehog` produce any hit later, publication must stop until the hit is explained or removed.
- `docker compose --profile demo config` should be verified with Rocket.Chat env vars cleared if the shell session already exports local testing credentials, otherwise the rendered config will echo those environment values even though they are not stored in the repo.

# Deployment

This document covers the public showcase deployment shape. It is intentionally generic and avoids private domains, private credentials, and client-specific infrastructure.

## Local Bring-Up

Start the infra stack:

```bash
./install.sh
```

Run the demos:

```bash
python daemon/main.py --demo-all
```

`install.sh` creates `.env` automatically from `.env.example`, generates local Rocket.Chat secrets if placeholders are still present, and warns if no Gemini API key is configured for AGY.

Run the demo container profile:

```bash
docker compose --profile demo up acli-daemon
```

The demo container profile is for file-backed rendering by default. For live room polling, configure credentials locally and run the Python daemon directly so secrets stay outside the repo. The Python daemon loads the repo `.env` automatically, including `GEMINI_API_KEY` or `GOOGLE_API_KEY` if you choose API-key auth for AGY.

## Reverse Proxy Guidance

The public repo does not ship private ingress or CDN configuration. In front of Rocket.Chat, use any standard reverse proxy that can:

- Terminate TLS
- Forward WebSocket traffic
- Route the public hostname to Rocket.Chat on port `65191` (the default port for our public showcase)
- Restrict monitoring ports to internal access only

Recommended public pattern:

- Rocket.Chat behind a reverse proxy on `https://your-domain.example.com`
- Grafana, Prometheus, and Loki exposed only on a trusted internal network or VPN
- The daemon process deployed on the same private network as Rocket.Chat

## Demo Bot Setup

To test the live public polling path:

1. Create a Rocket.Chat user for the demo bot.
2. Run `python daemon/main.py --configure-rc` to save Rocket.Chat credentials outside the repo, or set `ACLI_RC_USER`, `ACLI_RC_PASS`, and `ACLI_RC_URL` explicitly for one session.
   The saved credential file lives under `~/.config/clawd_business_suite/` unless `ACLI_RC_CREDENTIALS_FILE` overrides it.
3. Use the installer `./install.sh` to automatically provision the admin, the bot account, and the six default business channels:
   - `#executive-assistant`
   - `#contract-desk`
   - `#inventory-ops`
   - `#knowledge-desk`
   - `#signal-watch`
   - `#decision-lab`
   The provisioner also automatically invites the bot, persists credentials for subsequent runs, completes the Rocket.Chat setup wizard, and disables public self-registration so the demo opens directly into chat.
5. Run `python daemon/main.py --listen-room executive-assistant --listen-once`.
6. Remove local credentials with `python daemon/main.py --clear-rc-credentials` when the test is complete.

## Safety Notes For Live Testing

- The public daemon uses the authenticated Rocket.Chat username from the login response to avoid replying to its own messages.
- The polling loop catches transient HTTP failures and retries on the next interval instead of crashing.
- Only the matter's `default_responder` answers unmentioned room traffic. All other agents must be called with `@agent`.
- The credential helper is intentionally reversible: delete the saved file after testing, or skip the file entirely and use one-shot env vars.

## Later Publish Gates

The public repo still expects a later hardening pass before publishing:

- Fresh-checkout `docker compose up` validation
- Secret scanning with `gitleaks` and `trufflehog`
- Final documentation review
- Final license and positioning review

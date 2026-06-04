# Phase 8: Packaging, AGY Wiring, Isolated Test, GitHub Push

## Status entering Phase 8

Phase 7 gate is complete except two live-boot items (deferred). All code,
docs, security scans, and structural hardening are done. The remaining work
before a public GitHub push is purely operational:

1. Wire the real AGY adapter (sanitized) into the public repo.
2. Add `install.sh` + `.env.example` with a clean high-port map.
3. Run an isolated fresh-clone acceptance test.
4. Push to GitHub.

---

## Concrete work items

### 1. Sanitize and add the AGY adapter

**Source:** `development_channel/src/acli/adapters/agy.py`

**Problems to fix before copying:**
- Line 73–74: `_control_workspace` is hardcoded to
  `/Users/ed/King/clawd_2/development_channel/.acli_agy_control`.
  Must become env-configurable:
  `os.environ.get("ACLI_AGY_CONTROL_DIR", str(Path.home() / ".config/clawd_business_suite/agy_control"))`
- Line 119: discovery loop starts at `/Users/ed/King` — drop that
  machine-specific root; search only `Path.home()` and `Path.cwd()`.
- `GEMINI_CONFIG_DIR` default: `~/.gemini` is fine — already env-driven, no
  change needed.

**Deliverable:** `daemon/adapters/agy.py` in the public repo, cleanly
parameterised, no hardcoded machine paths.

### 2. Register AGY in the daemon

- `main.py / _build_adapters()`: import `AgyAdapter` and add key `"agy"` to
  the adapters dict.
- `core/models.py`: add `"agy"` to `DEFAULT_AGENT_IDS`.
- Default channels (`matters registry`): set `default_responder: "agy"` for
  the six business channels so real AGY replies come through.

### 3. Port map — use 65191–65199

Replace all compose/env defaults:

| Service    | Old default | New default |
|------------|-------------|-------------|
| Rocket.Chat HTTP | 3000 | 65191 |
| RC Metrics | 9458 | 65192 |
| NATS       | 4222 | 65193 |
| MongoDB    | 27017 | 65194 |

Update `docker-compose.yml`, `.env.example`, `docs/deployment.md`, and
`README.md` Quick Start.

### 4. `install.sh`

Target audience: developer who cloned the repo and has Docker + Python 3.10+.

Flow:
1. Check prerequisites: `docker`, `docker compose`, `python3`, `agy` binary.
2. Check ports 65191–65194 are free; warn if not.
3. Copy `.env.example` → `.env` if absent.
4. Ask user to paste their AGY demo API token (if applicable) or confirm
   `agy` is already authenticated.
5. Run `docker compose up -d`.
6. Wait for Rocket.Chat health endpoint.
7. Run `python3 scripts/provision_rc.py` to create bot user, default
   channels, and seed messages.
8. Print: `Rocket.Chat is ready at http://localhost:65191 — login: admin /
   <password from .env>`.

### 5. `.env.example`

```
# Rocket.Chat
HOST_PORT=65191
METRICS_PORT=65192
NATS_PORT_NUMBER=65193
MONGODB_PORT_NUMBER=65194

# Bot credentials (set before running install.sh)
ACLI_RC_URL=http://localhost:65191
ACLI_RC_USER=clawd-bot
ACLI_RC_PASS=change-me-before-use

# AGY control workspace (optional, defaults to ~/.config/clawd_business_suite/agy_control)
# ACLI_AGY_CONTROL_DIR=

# Admin account provisioned by install.sh
RC_ADMIN_USER=admin
RC_ADMIN_PASS=change-me-before-use
```

### 6. Isolated fresh-clone acceptance test

Before pushing, run exactly the outsider path:

```bash
cd /tmp
git clone /Users/ed/King/clawd_2/public_repos/clawd_business_suite clawd_test
cd clawd_test
# Ensure no inherited env
env -u ACLI_RC_URL -u ACLI_RC_USER -u ACLI_RC_PASS -u ACLI_DEFAULT_AGENT \
    -u ANTHROPIC_API_KEY -u OPENAI_API_KEY -u GEMINI_API_KEY \
    bash install.sh
# Verify RC loaded, bot replies in #executive-assistant
# Verify teardown: bash install.sh --uninstall removes containers + .env
cd /tmp && rm -rf clawd_test
```

Gate checks:
- `[ ]` Stack boots on 65191–65194, no port conflicts
- `[ ]` Rocket.Chat loads at `http://localhost:65191`
- `[ ]` Provisioner creates all 6 default channels
- `[ ]` `agy` adapter responds in at least one channel
- `[ ]` `--uninstall` tears down cleanly, no credential files left

### 7. GitHub push

- Confirm no secrets: `gitleaks detect --source . --no-banner --redact`
- Confirm compile: `python -m compileall daemon`
- Public GitHub repo: `https://github.com/mahdiCalraid/clawd_business_suite`
- SSH remote: `git@github.com:mahdiCalraid/clawd_business_suite.git`
- `git remote add origin git@github.com:mahdiCalraid/clawd_business_suite.git && git push -u origin master`
- Add repo description + topics: `rocketchat ai agents acli llm`

---

## What is explicitly NOT in Phase 8

- Live SaaS deploy or hosted demo instance
- Multi-provider support beyond AGY
- UI improvements or dashboards
- NemoClaw integration or cross-repo linking

---

## Implementation order

1. AGY adapter sanitize + copy → `daemon/adapters/agy.py`
2. Wire into `_build_adapters()` and models
3. Port map update in compose + `.env.example`
4. `install.sh`
5. Isolated acceptance test
6. GitHub push

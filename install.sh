#!/usr/bin/env bash
# Clawd Business Suite — installer
# Usage:
#   ./install.sh            — first-time setup and boot
#   ./install.sh --uninstall — tear down containers and remove local state

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$REPO_DIR/.env"
ENV_EXAMPLE="$REPO_DIR/.env.example"

RC_PORT="${HOST_PORT:-65191}"
RC_URL="http://localhost:${RC_PORT}"

# ── helpers ──────────────────────────────────────────────────────────────────

info()  { printf '\033[0;32m[install]\033[0m %s\n' "$*"; }
warn()  { printf '\033[0;33m[install]\033[0m %s\n' "$*"; }
die()   { printf '\033[0;31m[install]\033[0m ERROR: %s\n' "$*" >&2; exit 1; }

require_cmd() {
  command -v "$1" >/dev/null 2>&1 || die "'$1' is required but not found. Install it first."
}

port_in_use() {
  lsof -iTCP:"$1" -sTCP:LISTEN -t >/dev/null 2>&1
}

wait_for_http() {
  local url="$1" label="$2" retries="${3:-60}" delay="${4:-3}"
  info "Waiting for $label to be ready at $url …"
  for i in $(seq 1 "$retries"); do
    if curl -sf --max-time 3 "$url" >/dev/null 2>&1; then
      info "$label is up."
      return 0
    fi
    sleep "$delay"
  done
  die "$label did not respond after $((retries * delay)) seconds."
}

# ── uninstall ─────────────────────────────────────────────────────────────────

if [[ "${1:-}" == "--uninstall" ]]; then
  info "Stopping and removing containers…"
  cd "$REPO_DIR"
  docker compose down -v 2>/dev/null || true
  info "Removing .env…"
  rm -f "$ENV_FILE"
  info "Removing AGY control workspace…"
  AGY_CTRL="${ACLI_AGY_CONTROL_DIR:-$HOME/.config/clawd_business_suite/agy_control}"
  rm -rf "$AGY_CTRL"
  info "Uninstall complete. RC credentials (if any) at ~/.config/clawd_business_suite/ were not removed."
  info "Run: rm -rf ~/.config/clawd_business_suite  to remove all local state."
  exit 0
fi

# ── prerequisite checks ───────────────────────────────────────────────────────

info "Checking prerequisites…"
require_cmd docker
require_cmd python3

if ! python3 -c "import requests" >/dev/null 2>&1; then
  info "Installing Python dependencies (requests) via pip..."
  python3 -m pip install -r "$REPO_DIR/requirements.txt" || die "Failed to install Python dependencies."
fi

if ! docker compose version >/dev/null 2>&1; then
  die "'docker compose' plugin not found. Install Docker Desktop or the Compose plugin."
fi

if ! command -v agy >/dev/null 2>&1 && \
   ! [[ -x "$HOME/.local/bin/agy" ]] && \
   ! [[ -x "/opt/homebrew/bin/agy" ]]; then
  warn "'agy' (Google Antigravity CLI) not found on PATH."
  warn "The daemon will fall back to mock responses until agy is installed."
  warn "Install: https://ai.google.dev/gemini-api/docs/get-started/agy-cli"
fi

# ── port availability ─────────────────────────────────────────────────────────

for port in 65191 65192 65193 65194 65195 65196 65197; do
  if port_in_use "$port"; then
    warn "Port $port is already in use. Edit .env to reassign it."
  fi
done

# ── .env setup ────────────────────────────────────────────────────────────────

if [[ ! -f "$ENV_FILE" ]]; then
  info "Creating .env from .env.example…"
  cp "$ENV_EXAMPLE" "$ENV_FILE"
  echo ""
  info "Set a strong password for the RC admin and bot accounts in .env:"
  printf '  RC_ADMIN_PASS=<your-password>\n'
  printf '  ACLI_RC_PASS=<your-password>\n\n'
  read -r -p "Press Enter once you have edited .env (or Ctrl-C to abort): "
fi

# Source .env so variables are available for the provisioner
set -a; source "$ENV_FILE"; set +a

RC_PORT="${HOST_PORT:-65191}"
RC_URL="http://localhost:${RC_PORT}"

# ── boot the stack ────────────────────────────────────────────────────────────

info "Starting containers (this may take a few minutes on first run)…"
cd "$REPO_DIR"
docker compose up -d rocketchat nats mongodb mongodb-init

wait_for_http "${RC_URL}/api/info" "Rocket.Chat" 80 5

# ── provision ─────────────────────────────────────────────────────────────────

if [[ -f "$REPO_DIR/scripts/provision_rc.py" ]]; then
  info "Provisioning bot account and default channels…"
  python3 "$REPO_DIR/scripts/provision_rc.py" \
    --url "$RC_URL" \
    --admin-user "${RC_ADMIN_USER:-admin}" \
    --admin-pass "${RC_ADMIN_PASS:-change-me-before-use}" \
    --bot-user "${ACLI_RC_USER:-clawd-bot}" \
    --bot-pass "${ACLI_RC_PASS:-change-me-before-use}" \
  || warn "Provisioner exited non-zero — the RC stack is still running. Check the output above."
fi

# ── done ──────────────────────────────────────────────────────────────────────

echo ""
info "================================================================"
info "  Rocket.Chat is ready at ${RC_URL}"
info "  Login: ${RC_ADMIN_USER:-admin} / (your RC_ADMIN_PASS from .env)"
info "  Default channels: #executive-assistant, #contract-desk,"
info "    #inventory-ops, #knowledge-desk, #signal-watch, #decision-lab"
info "================================================================"
echo ""
info "To start the ACLI daemon in demo mode:"
echo "  python3 daemon/main.py --demo-all"
echo ""
info "To watch a live room:"
echo "  python3 daemon/main.py --listen-room executive-assistant"
echo ""
info "To uninstall: ./install.sh --uninstall"

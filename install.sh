#!/usr/bin/env bash
# Clawd Business Suite — installer
# Usage:
#   ./install.sh            — first-time setup and boot
#   ./install.sh --uninstall — tear down containers and remove local state

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$REPO_DIR/.env"
ENV_EXAMPLE="$REPO_DIR/.env.example"
PID_FILE="$REPO_DIR/.clawd_business_suite_daemon.pid"
LOG_FILE="$REPO_DIR/clawd_business_suite_daemon.log"
TMUX_SESSION="clawd_business_suite_daemon"
SAMPLE_API_KEYS_FILE="${SAMPLE_API_KEYS_FILE:-/Users/ed/King/sample_api_keys.txt}"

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

random_secret() {
  python3 -c 'import secrets; print(secrets.token_urlsafe(24))'
}

replace_env_value() {
  local key="$1" value="$2"
  python3 - "$ENV_FILE" "$key" "$value" <<'PY'
from pathlib import Path
import re
import sys

env_path = Path(sys.argv[1])
key = sys.argv[2]
value = sys.argv[3]
text = env_path.read_text(encoding="utf-8")
pattern = rf"(?m)^{re.escape(key)}=.*$"
replacement = f"{key}={value}"
if re.search(pattern, text):
    text = re.sub(pattern, replacement, text)
else:
    if text and not text.endswith("\n"):
        text += "\n"
    text += replacement + "\n"
env_path.write_text(text, encoding="utf-8")
PY
}

read_sample_gemini_key() {
  [[ -f "$SAMPLE_API_KEYS_FILE" ]] || return 1
  python3 - "$SAMPLE_API_KEYS_FILE" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8", errors="replace")
for raw_line in text.splitlines():
    line = raw_line.strip()
    if not line or line.startswith("#"):
        continue
    if "=" in line:
        key, value = line.split("=", 1)
        if key.strip() not in {"GEMINI_API_KEY", "GOOGLE_API_KEY"}:
            continue
        value = value.strip().strip('"').strip("'")
    else:
        value = line
    if re.match(r"^[A-Za-z0-9_.-]{20,}$", value):
        print(value)
        raise SystemExit(0)
raise SystemExit(1)
PY
}

ensure_env_defaults() {
  if [[ ! -f "$ENV_FILE" ]]; then
    info "Creating .env from .env.example…"
    cp "$ENV_EXAMPLE" "$ENV_FILE"
  fi

  if grep -q '^RC_ADMIN_PASS=change-me-before-use$' "$ENV_FILE"; then
    replace_env_value "RC_ADMIN_PASS" "$(random_secret)"
  fi
  if grep -q '^ACLI_RC_PASS=change-me-before-use$' "$ENV_FILE"; then
    replace_env_value "ACLI_RC_PASS" "$(random_secret)"
  fi
  if grep -q '^ACLI_RC_URL=http://localhost:65191$' "$ENV_FILE"; then
    replace_env_value "ACLI_RC_URL" "$RC_URL"
  fi
  if grep -q '^ROOT_URL=http://localhost:65191$' "$ENV_FILE"; then
    replace_env_value "ROOT_URL" "$RC_URL"
  fi
  if grep -q '^GEMINI_API_KEY=$' "$ENV_FILE" && [[ -z "${GEMINI_API_KEY:-}" ]]; then
    if SAMPLE_GEMINI_KEY="$(read_sample_gemini_key)"; then
      replace_env_value "GEMINI_API_KEY" "$SAMPLE_GEMINI_KEY"
      info "Loaded GEMINI_API_KEY into local .env from sample API key file."
    else
      warn "No usable GEMINI_API_KEY found in $SAMPLE_API_KEYS_FILE."
    fi
  fi
}

# ── uninstall ─────────────────────────────────────────────────────────────────

if [[ "${1:-}" == "--uninstall" ]]; then
  if command -v tmux >/dev/null 2>&1 && tmux has-session -t "$TMUX_SESSION" >/dev/null 2>&1; then
    info "Stopping tmux daemon session ${TMUX_SESSION}…"
    tmux kill-session -t "$TMUX_SESSION" >/dev/null 2>&1 || true
  fi
  if [[ -f "$PID_FILE" ]]; then
    DAEMON_PID="$(cat "$PID_FILE" 2>/dev/null || true)"
    if [[ -n "$DAEMON_PID" ]] && kill -0 "$DAEMON_PID" >/dev/null 2>&1; then
      info "Stopping local showcase daemon…"
      kill "$DAEMON_PID" >/dev/null 2>&1 || true
    fi
    rm -f "$PID_FILE"
  fi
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

ensure_env_defaults

# Source .env so variables are available for the provisioner
set -a; source "$ENV_FILE"; set +a

RC_PORT="${HOST_PORT:-65191}"
RC_URL="http://localhost:${RC_PORT}"

if [[ -n "${GOOGLE_API_KEY:-}" || -n "${GEMINI_API_KEY:-}" ]]; then
  info "AGY API key detected in .env."
else
  warn "No GEMINI_API_KEY or GOOGLE_API_KEY found in .env."
  warn "Live AGY responses will require a configured key; otherwise the daemon falls back to mock."
fi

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

# ── local listener daemon ─────────────────────────────────────────────────────

if [[ -f "$PID_FILE" ]]; then
  EXISTING_PID="$(cat "$PID_FILE" 2>/dev/null || true)"
  if [[ -n "$EXISTING_PID" ]] && kill -0 "$EXISTING_PID" >/dev/null 2>&1; then
    info "Local ACLI showcase daemon is already running (pid $EXISTING_PID)."
  else
    rm -f "$PID_FILE"
  fi
fi

if [[ ! -f "$PID_FILE" ]]; then
  info "Starting local ACLI showcase daemon for all demo channels…"
  if command -v tmux >/dev/null 2>&1; then
    tmux has-session -t "$TMUX_SESSION" >/dev/null 2>&1 || \
      tmux new-session -d -s "$TMUX_SESSION" "cd '$REPO_DIR' && exec python3 daemon/main.py --listen-all >> '$LOG_FILE' 2>&1"
    DAEMON_PID="$(tmux display-message -p -t "$TMUX_SESSION" '#{pane_pid}')"
  else
    (
      cd "$REPO_DIR"
      exec python3 daemon/main.py --listen-all >> "$LOG_FILE" 2>&1
    ) &
    DAEMON_PID="$!"
  fi
  echo "$DAEMON_PID" > "$PID_FILE"
  sleep 2
  if kill -0 "$DAEMON_PID" >/dev/null 2>&1; then
    info "Local ACLI showcase daemon started (pid $DAEMON_PID, log $LOG_FILE)."
  else
    warn "Local ACLI showcase daemon exited early. Check $LOG_FILE."
    rm -f "$PID_FILE"
  fi
fi

# ── done ──────────────────────────────────────────────────────────────────────

echo ""
info "================================================================"
info "  Rocket.Chat is ready at ${RC_URL}"
info "  Login: ${RC_ADMIN_USER:-admin} / (your RC_ADMIN_PASS from .env)"
info "  Local .env created at ${ENV_FILE}"
info "  Default channels: #executive-assistant, #contract-desk,"
info "    #inventory-ops, #knowledge-desk, #signal-watch, #decision-lab"
info "================================================================"
echo ""
info "To start the ACLI daemon in demo mode:"
echo "  python3 daemon/main.py --demo-all"
echo ""
info "The local ACLI listener is started automatically by install.sh."
echo "  tail -f clawd_business_suite_daemon.log"
echo ""
info "To watch a live room:"
echo "  python3 daemon/main.py --listen-room executive-assistant"
echo ""
info "To uninstall: ./install.sh --uninstall"

#!/usr/bin/env bash
# scripts/deploy_demo.sh — Provision or reset a demo in the shared RC instance.
#
# Usage:
#   ./scripts/deploy_demo.sh <slug>           # provision demo users and channels
#   ./scripts/deploy_demo.sh --reset <slug>   # reset demo channels and re-provision
#
# Reads RC connection details from .env in the project root.
# Reads demo config from demos/<slug>/manifest.json.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

usage() {
    echo "Usage: $0 [--reset] <demo_slug>"
    echo ""
    echo "Examples:"
    echo "  $0 universal_demo"
    echo "  $0 --reset small_design_firm"
    exit 1
}

# Parse args
RESET=false
SLUG=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --reset) RESET=true; shift ;;
        --help|-h) usage ;;
        -*) echo "Unknown option: $1"; usage ;;
        *) SLUG="$1"; shift ;;
    esac
done

[[ -z "$SLUG" ]] && usage

DEMO_DIR="$PROJECT_ROOT/demos/$SLUG"
MANIFEST="$DEMO_DIR/manifest.json"

if [[ ! -f "$MANIFEST" ]]; then
    echo "❌ Demo not found: $DEMO_DIR"
    echo "   Available demos:"
    ls "$PROJECT_ROOT/demos/" | grep -v README | grep -v general | sed 's/^/     /'
    exit 1
fi

# Load project .env
ENV_FILE="$PROJECT_ROOT/.env"
if [[ -f "$ENV_FILE" ]]; then
    set -a
    # shellcheck disable=SC1090
    source "$ENV_FILE"
    set +a
fi

# Required: RC connection
RC_URL="${RC_URL:-${ROOT_URL:-http://localhost:65191}}"
RC_ADMIN_USER="${RC_ADMIN_USER:-admin}"
RC_ADMIN_PASS="${RC_ADMIN_PASS:-}"
RC_BOT_USER="${RC_BOT_USER:-${ACLI_RC_USER:-clawd-bot}}"
RC_BOT_PASS="${RC_BOT_PASS:-${ACLI_RC_PASS:-}}"

if [[ -z "$RC_ADMIN_PASS" ]]; then
    echo "❌ RC_ADMIN_PASS is not set. Add it to .env or export it."
    exit 1
fi

# Parse manifest fields with python3 (no jq dependency)
read_manifest() {
    python3 -c "
import json, sys
m = json.load(open('$MANIFEST'))
print(m.get('$1', ''))
"
}

read_manifest_list() {
    python3 -c "
import json, sys
m = json.load(open('$MANIFEST'))
for item in m.get('$1', []):
    print(item)
"
}

read_manifest_dict_val() {
    python3 -c "
import json, sys
m = json.load(open('$MANIFEST'))
d = m.get('$1', {})
print(d.get('$2', ''))
"
}

DISPLAY_NAME="$(read_manifest display_name)"
RC_TEAM="$(read_manifest rc_team_name)"
VISITOR_USER="$(read_manifest_dict_val demo_users visitor)"
MANAGER_USER="$(read_manifest_dict_val demo_users manager)"

CHANNELS=($(read_manifest_list channels))

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Deploy Demo: $DISPLAY_NAME ($SLUG)"
echo "  RC: $RC_URL"
if [[ "$RESET" == "true" ]]; then
    echo "  Mode: RESET"
fi
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Python provisioner inline
python3 - <<PYEOF
import json, sys, urllib.request, urllib.error, os, secrets, pathlib

RC_URL       = "$RC_URL"
ADMIN        = "$RC_ADMIN_USER"
ADMINPW      = "$RC_ADMIN_PASS"
BOT_USER     = "$RC_BOT_USER"
BOT_PASS     = "$RC_BOT_PASS"
VISITOR      = "$VISITOR_USER"
MANAGER      = "$MANAGER_USER"
TEAM         = "$RC_TEAM"
SLUG         = "$SLUG"
PROJECT_ROOT = "$PROJECT_ROOT"
RESET        = "$RESET" == "true"
CHANNELS     = [c for c in """${CHANNELS[*]:-}""".split() if c]

def api(method, endpoint, data=None, token=None, uid=None):
    url = f"{RC_URL}/api/v1/{endpoint}"
    body = json.dumps(data).encode() if data else b""
    req = urllib.request.Request(
        url, data=body if method != "GET" else None, method=method,
        headers={"Content-Type": "application/json",
                 **({"X-Auth-Token": token, "X-User-Id": uid} if token else {})},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:    return json.loads(e.read())
        except: return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": str(e)}

def login(user, pw):
    r = api("POST", "login", {"user": user, "password": pw})
    if r.get("status") == "success":
        return r["data"]["authToken"], r["data"]["userId"]
    raise RuntimeError(f"Login failed for {user}: {r.get('error', r)}")

def ensure_user(tok, uid, username, display, email, pw, roles=None):
    r = api("POST", "users.create", {
        "username": username, "name": display, "email": email,
        "password": pw, "roles": roles or ["user"], "verified": True, "active": True
    }, tok, uid)
    if r.get("success"):
        print(f"  ✅ Created user @{username}")
        return r["user"]["_id"]
    r2 = api("GET", f"users.info?username={username}", token=tok, uid=uid)
    if r2.get("success"):
        existing_uid = r2["user"]["_id"]
        # Update the password to keep it in sync with current deployment credentials
        api("POST", "users.update", {"userId": existing_uid, "data": {"password": pw}}, tok, uid)
        print(f"  ℹ️  User @{username} already exists (password updated)")
        return existing_uid
    raise RuntimeError(f"Cannot create or find @{username}: {r.get('error', r)}")

def ensure_channel(tok, uid, name, members=None):
    r = api("POST", "channels.create", {"name": name, "members": members or []}, tok, uid)
    if r.get("success"):
        ch_id = r["channel"]["_id"]
        print(f"  ✅ Created channel #{name} (id={ch_id})")
        return ch_id
    for n in [name, name.replace("-","_"), name.replace("_","-")]:
        r2 = api("GET", f"channels.info?roomName={n}", token=tok, uid=uid)
        if r2.get("success"):
            ch_id = r2["channel"]["_id"]
            print(f"  ℹ️  Channel #{n} already exists (id={ch_id})")
            return ch_id
    raise RuntimeError(f"Cannot create or find #{name}: {r.get('error', r)}")

def invite_user(tok, uid, room_id, user_id):
    r = api("POST", "channels.invite", {"roomId": room_id, "userId": user_id}, tok, uid)
    if not r.get("success"):
        print(f"  ℹ️  Invite note: {r.get('error','already in room')}")

def archive_channel(tok, uid, name):
    for n in [name, name.replace("-","_")]:
        r = api("GET", f"channels.info?roomName={n}", token=tok, uid=uid)
        if r.get("success"):
            ch_id = r["channel"]["_id"]
            api("POST", "channels.archive", {"roomId": ch_id}, tok, uid)
            api("POST", "channels.delete", {"roomId": ch_id}, tok, uid)
            print(f"  🗑  Removed channel #{n}")
            return
    print(f"  ℹ️  Channel #{name} not found for removal")

# --- Main provisioning flow ---
print(f"[1/4] Logging in as admin...")
try:
    tok, uid = login(ADMIN, ADMINPW)
    print(f"  ✅ Admin logged in (uid={uid})")
except RuntimeError as e:
    print(f"  ❌ {e}")
    sys.exit(1)

if RESET:
    print(f"\n[RESET] Removing existing channels...")
    for ch in CHANNELS:
        archive_channel(tok, uid, ch)

# Try loading configured values for DEMO_PASSWORD, or generate a random one
demo_pw = os.environ.get("DEMO_PASSWORD", "").strip()
if not demo_pw:
    demo_pw = f"Demo.{secrets.token_hex(4)}!"

print(f"\n[2/4] Creating demo users...")
vis_id  = ensure_user(tok, uid, VISITOR, f"{TEAM} Visitor", f"{VISITOR}@demo.example", demo_pw)
mgr_id  = ensure_user(tok, uid, MANAGER, f"{TEAM} Manager", f"{MANAGER}@demo.example", demo_pw)

bot_id = None
if BOT_PASS:
    bot_id = ensure_user(tok, uid, BOT_USER, "Clawd Bot", f"{BOT_USER}@demo.example", BOT_PASS, roles=["user","bot"])

print(f"\n[3/4] Creating channels and provisioning matter workspaces...")
p_root = pathlib.Path(PROJECT_ROOT)
for ch in CHANNELS:
    ch_id = ensure_channel(tok, uid, ch, members=[VISITOR, MANAGER])
    invite_user(tok, uid, ch_id, vis_id)
    invite_user(tok, uid, ch_id, mgr_id)
    if bot_id:
        invite_user(tok, uid, ch_id, bot_id)

    # Initialize a local matter directory under demos/<slug>/channels/<channel_name>
    ch_dir = p_root / "demos" / SLUG / "channels" / ch
    ch_dir.mkdir(parents=True, exist_ok=True)
    
    # Read the channel info from channels/ch_name.json if it exists to get agent profile and allowed dirs
    ch_config_file = p_root / "demos" / SLUG / "channels" / f"{ch}.json"
    agent_profile = "executive_assistant"
    allowed_read = ["../../general_files", "../../policy_files", "../../workspace_seed"]
    allowed_write = ["../../workspace_seed"]
    if ch_config_file.exists():
        try:
            ch_config = json.loads(ch_config_file.read_text(encoding="utf-8"))
            agent_profile = ch_config.get("agent_profile", agent_profile)
            # Map allowed dirs to relative paths from channel dir
            allowed_read = ["../../" + d for d in ch_config.get("allowed_read_dirs", [])]
            allowed_write = ["../../" + d for d in ch_config.get("allowed_write_dirs", [])]
        except Exception as e:
            print(f"  ⚠️  Failed to read channel config: {e}")

    # Now write acli/matter.json inside channel dir
    acli_dir = ch_dir / "acli"
    acli_dir.mkdir(parents=True, exist_ok=True)
    matter_data = {
        "matter_id": f"{SLUG}-{ch}-demo",
        "workspace": ".",
        "channel": {
            "name": ch,
            "room_id": ch_id
        },
        "default_agent": "agy",
        "default_responder": "agy",
        "active_agents": ["mock", "agy"],
        "allowed_read_dirs": allowed_read,
        "allowed_write_dirs": allowed_write,
        "local_conventions": {},
        "workflow_name": ch,
        "agent_profile": agent_profile
    }
    
    try:
        (acli_dir / "matter.json").write_text(json.dumps(matter_data, indent=2) + "\n", encoding="utf-8")
        
        # Write default settings.json
        (acli_dir / "acli_settings.json").write_text(json.dumps({
            "conversation_context_messages": 12,
            "agent_models": {
                "agy": {
                    "default_model": "Gemini 1.5 Pro"
                }
            }
        }, indent=2) + "\n", encoding="utf-8")
        
        # Write default sessions.json
        (acli_dir / "sessions.json").write_text(json.dumps({
            "matter_id": f"{SLUG}-{ch}-demo",
            "workspace": ".",
            "channel": {
                "name": ch,
                "room_id": ch_id
            },
            "agents": {}
        }, indent=2) + "\n", encoding="utf-8")
        print(f"  📝 Provisioned matter state under {ch_dir.relative_to(p_root)}")
    except Exception as e:
        print(f"  ⚠️  Failed to write matter config: {e}")

print(f"\n[4/4] Done!")
print(f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Demo ready: {TEAM}
  URL: $RC_URL

  Visitor login:
    Username: {VISITOR}
    Password: {demo_pw}

  Manager login:
    Username: {MANAGER}
    Password: {demo_pw}

  Channels: {', '.join('#' + c for c in CHANNELS)}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")
PYEOF

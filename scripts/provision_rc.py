#!/usr/bin/env python3
"""
scripts/provision_rc.py — Simplified Rocket.Chat provisioner for Clawd Business Suite.
Creates the bot user and the 6 default business channels.
Safe and idempotent to re-run.
"""

import argparse
import json
import os
import subprocess
import sys
import urllib.request
import urllib.error
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from daemon.env import load_repo_env

DEFAULT_CHANNELS = [
    "executive-assistant",
    "contract-desk",
    "inventory-ops",
    "knowledge-desk",
    "signal-watch",
    "decision-lab"
]

def _api(url, method, endpoint, data=None, token=None, uid=None):
    api_url = f"{url}/api/v1/{endpoint}"
    body = json.dumps(data).encode("utf-8") if data else b""
    req = urllib.request.Request(
        api_url,
        data=body if method != "GET" else None,
        method=method,
        headers={
            "Content-Type": "application/json",
            **({"X-Auth-Token": token, "X-User-Id": uid} if token else {}),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8"))
        except Exception:
            return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": str(e)}

def login(url, user, password):
    r = _api(url, "POST", "login", {"user": user, "password": password})
    if r.get("status") == "success":
        return r["data"]["authToken"], r["data"]["userId"]
    raise RuntimeError(f"Login failed for {user}: {r.get('error', r)}")

def create_user(url, tok, uid, username, name, email, password, roles=None):
    payload = {
        "username": username,
        "name": name,
        "email": email,
        "password": password,
        "roles": roles or ["user"],
        "verified": True,
        "active": True
    }
    r = _api(url, "POST", "users.create", payload, tok, uid)
    if r.get("success"):
        print(f"  ✅ Created user @{username} (id={r['user']['_id']})")
        return r["user"]["_id"]
    
    r2 = _api(url, "GET", f"users.info?username={username}", token=tok, uid=uid)
    if r2.get("success"):
        existing_id = r2["user"]["_id"]
        print(f"  ℹ️  User @{username} already exists (id={existing_id})")
        return existing_id
    raise RuntimeError(f"Cannot create or find @{username}: {r.get('error', r)}")

def create_channel(url, tok, uid, name):
    r = _api(url, "POST", "channels.create", {"name": name}, tok, uid)
    if r.get("success"):
        ch_id = r["channel"]["_id"]
        print(f"  ✅ Created channel #{name} (id={ch_id})")
        return ch_id
    
    for lookup in [name, name.replace("-", "_"), name.replace("_", "-")]:
        r2 = _api(url, "GET", f"channels.info?roomName={lookup}", token=tok, uid=uid)
        if r2.get("success"):
            ch_id = r2["channel"]["_id"]
            print(f"  ℹ️  Channel #{lookup} already exists (id={ch_id})")
            return ch_id
    raise RuntimeError(f"Cannot create or find #{name}: {r.get('error', r)}")

def invite(url, tok, uid, room_id, user_id):
    r = _api(url, "POST", "channels.invite", {"roomId": room_id, "userId": user_id}, tok, uid)
    if r.get("success"):
        print(f"  ✅ Invited bot ({user_id}) to room ({room_id})")
    else:
        print(f"  ℹ️  Invite bot status: {r.get('error', 'already in room')}")


def update_setting(url, tok, uid, key, value):
    r = _api(url, "POST", f"settings/{key}", {"value": value}, tok, uid)
    if not r.get("success"):
        raise RuntimeError(f"Failed to set {key}: {r.get('error', r)}")
    print(f"  ✅ Set workspace setting {key}={value!r}")


def finalize_demo_workspace(project_root: Path):
    """
    Rocket.Chat 8 leaves self-managed workspaces in setup-wizard state unless
    cloud registration is completed. For this public localhost demo, seed local
    placeholder cloud fields directly in Mongo so the wizard stays completed.
    """
    mongo_js = """
db.rocketchat_settings.updateOne({_id:"Cloud_Workspace_Client_Id"},{$set:{value:"clawd-demo-local"}});
db.rocketchat_settings.updateOne({_id:"Cloud_Workspace_Client_Secret"},{$set:{value:"clawd-demo-local-secret"}});
db.rocketchat_settings.updateOne({_id:"Cloud_Workspace_Name"},{$set:{value:"Clawd Business Suite Demo"}});
db.rocketchat_settings.updateOne({_id:"Accounts_RegistrationForm"},{$set:{value:"Disabled"}});
db.rocketchat_settings.updateOne({_id:"Accounts_EmailVerification"},{$set:{value:false}});
db.rocketchat_settings.updateOne({_id:"Accounts_TwoFactorAuthentication_Enabled"},{$set:{value:false}});
db.rocketchat_settings.updateOne({_id:"Accounts_TwoFactorAuthentication_By_Email_Enabled"},{$set:{value:false}});
db.rocketchat_settings.updateOne({_id:"Accounts_TwoFactorAuthentication_By_TOTP_Enabled"},{$set:{value:false}});
db.rocketchat_settings.updateOne({_id:"Show_Setup_Wizard"},{$set:{value:"completed"}});
db.rocketchat_settings.updateOne({_id:"Deployment_FingerPrint_Verified"},{$set:{value:true}});
db.users.updateMany({},{$unset:{"services.totp":1,"services.email2fa":1,"services.emailCode":1}});
"""
    cmd = [
        "docker",
        "compose",
        "exec",
        "-T",
        "mongodb",
        "mongosh",
        "mongodb://localhost:27017/rocketchat?directConnection=true",
        "--quiet",
        "--eval",
        mongo_js,
    ]
    subprocess.run(cmd, cwd=project_root, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    print("  ✅ Finalized demo workspace bootstrap in MongoDB")

def main():
    load_repo_env(PROJECT_ROOT)
    parser = argparse.ArgumentParser(description="Provision Rocket.Chat bot and channels.")
    parser.add_argument("--url", required=True, help="Rocket.Chat URL")
    parser.add_argument("--admin-user", required=True, help="Admin username")
    parser.add_argument("--admin-pass", required=True, help="Admin password")
    parser.add_argument("--bot-user", required=True, help="Bot username")
    parser.add_argument("--bot-pass", required=True, help="Bot password")
    args = parser.parse_args()

    print("\n[Provision] Bootstrapping Rocket.Chat...")
    
    # 1. Login
    admin_tok, admin_uid = login(args.url, args.admin_user, args.admin_pass)
    print(f"  ✅ Admin login successful (uid={admin_uid})")

    # 2. Create bot user
    bot_id = create_user(
        args.url, admin_tok, admin_uid,
        args.bot_user, "Clawd Bot", f"{args.bot_user}@example.com", args.bot_pass,
        roles=["user", "bot"]
    )

    # 3. Create channels and update matter files
    project_root = PROJECT_ROOT
    channel_ids = {}

    for ch_name in DEFAULT_CHANNELS:
        ch_id = create_channel(args.url, admin_tok, admin_uid, ch_name)
        channel_ids[ch_name] = ch_id
        invite(args.url, admin_tok, admin_uid, ch_id, bot_id)

        # Update the matter config if it exists
        dir_name = ch_name.replace("-", "_")
        matter_file = project_root / "examples" / dir_name / "acli" / "matter.json"
        if matter_file.exists():
            try:
                data = json.loads(matter_file.read_text(encoding="utf-8"))
                data["channel"]["room_id"] = ch_id
                data["channel"]["name"] = ch_name
                matter_file.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
                print(f"  📝 Updated matter room ID in {matter_file.relative_to(project_root)}")
            except Exception as e:
                print(f"  ⚠️  Failed to update matter config: {e}")

    # 4. Save config JSON
    config_out = {
        "rc_url": args.url,
        "admin_uid": admin_uid,
        "channels": {
            name: {"id": cid, "type": "channel"}
            for name, cid in channel_ids.items()
        },
        "users": {args.bot_user: {"id": bot_id}}
    }
    
    config_dir = project_root / "scripts"
    config_dir.mkdir(parents=True, exist_ok=True)
    out_path = config_dir / "rc_config.json"
    out_path.write_text(json.dumps(config_out, indent=2) + "\n", encoding="utf-8")
    print(f"  ✅ Saved provision config to scripts/rc_config.json")

    # 5. Save credentials for local runs to ~/.config/clawd_business_suite/rocket_chat_credentials.json
    local_creds_dir = Path.home() / ".config" / "clawd_business_suite"
    local_creds_dir.mkdir(parents=True, exist_ok=True)
    local_creds_file = local_creds_dir / "rocket_chat_credentials.json"
    local_payload = {
        "url": args.url,
        "username": args.bot_user,
        "password": args.bot_pass
    }
    try:
        local_creds_file.write_text(json.dumps(local_payload, indent=2) + "\n", encoding="utf-8")
        local_creds_file.chmod(0o600)
        print(f"  ✅ Saved bot credentials for local runs to {local_creds_file}")
    except Exception as e:
        print(f"  ⚠️  Failed to save local bot credentials file: {e}")

    # 6. Finish the demo workspace state so fresh installs land in chat, not the
    # Rocket.Chat setup wizard / cloud registration flow.
    update_setting(args.url, admin_tok, admin_uid, "Accounts_EmailVerification", False)
    update_setting(args.url, admin_tok, admin_uid, "Accounts_RegistrationForm", "Disabled")
    update_setting(args.url, admin_tok, admin_uid, "Show_Setup_Wizard", "completed")
    try:
        finalize_demo_workspace(project_root)
    except Exception as e:
        print(f"  ⚠️  Failed to persist completed setup wizard state across restart: {e}")

    print("\n[Provision] COMPLETE!\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\n❌ Provisioning failed: {exc}", file=sys.stderr)
        sys.exit(1)

#!/usr/bin/env python3
"""
Garmin Connect FIT File Uploader
Syncs a folder with FIT files to Garmin Connect, uploading only new files.
"""

import os
import sys
import json
import argparse
import getpass
from pathlib import Path
from garminconnect import Garmin

STATE_FILE_NAME = ".garmin_upload_state.json"
TOKEN_STORE = os.path.expanduser("~/.garminconnect/garmin_tokens.json")


def prompt_mfa() -> str:
    """Prompt user for MFA code when 2FA is enabled."""
    return input("Enter your Garmin Connect MFA code: ")


def load_state(state_file: str) -> dict:
    """Load previously uploaded file hashes."""
    if os.path.exists(state_file):
        with open(state_file, "r") as f:
            return json.load(f)
    return {"uploaded_files": {}}


def save_state(state: dict, state_file: str):
    """Save uploaded file hashes."""
    with open(state_file, "w") as f:
        json.dump(state, f, indent=2)


def upload_fit_files(folder: str, email: str, password: str, token_store: str = TOKEN_STORE):
    """Upload new FIT files from folder to Garmin Connect."""
    folder_path = Path(folder)

    if not folder_path.is_dir():
        print(f"❌ Error: Folder '{folder}' does not exist")
        sys.exit(1)

    # State file is always stored in the upload folder
    state_file = str(folder_path / STATE_FILE_NAME)

    # Load state
    state = load_state(state_file)
    uploaded_files = state.get("uploaded_files", {})

    # Find FIT files
    fit_files = sorted(folder_path.glob("*.fit"))

    if not fit_files:
        print(f"ℹ️  No FIT files found in '{folder}'")
        return

    print(f"📂 Found {len(fit_files)} FIT file(s)")

    # Identify new files
    new_files = []
    for fit_file in fit_files:
        filename = fit_file.name
        if filename not in uploaded_files:
            new_files.append(fit_file)

    if not new_files:
        print("⏭️  All files have been uploaded previously. Nothing to do.")
        return

    print(f"🆕  Found {len(new_files)} new file(s) to upload")

    # Connect to Garmin
    try:
        print("🔐 Authenticating with Garmin Connect...")
        garmin = Garmin(email, password, prompt_mfa=prompt_mfa)
        garmin.login(tokenstore=token_store)
        print("✅ Authentication successful")
    except Exception as e:
        print(f"❌ Error: Failed to authenticate with Garmin Connect: {e}")
        garmin.logout(tokenstore=token_store)
        sys.exit(1)

    # Upload new files
    uploaded_count = 0
    for fit_file in new_files:
        try:
            print(f"⬆️  Uploading {fit_file.name}...", end=" ", flush=True)
            garmin.upload_activity(str(fit_file))
            uploaded_files[fit_file.name] = True
            print("✅ Done")
            uploaded_count += 1
        except Exception as e:
            print(f"❌ Error: {e}")

    # Save state
    state["uploaded_files"] = uploaded_files
    save_state(state, state_file)
    print(f"\n📊 Upload complete: {uploaded_count}/{len(new_files)} successful")


def main():
    parser = argparse.ArgumentParser(
        description="Sync a folder with FIT files to Garmin Connect",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python uploader.py --folder ./activities --email user@example.com --password mypassword
  python uploader.py -f ./fit_files -e user@example.com (prompts for password)
  python uploader.py -f ./fit_files -e user@example.com --password mypassword (supports 2FA)
        """
    )

    parser.add_argument(
        "-f", "--folder",
        required=True,
        help="Folder containing FIT files"
    )
    parser.add_argument(
        "-e", "--email",
        default=os.getenv("GARMIN_EMAIL"),
        help="Garmin Connect email address (env: GARMIN_EMAIL)"
    )
    parser.add_argument(
        "-p", "--password",
        default=os.getenv("GARMIN_PASSWORD"),
        help="Garmin Connect password (env: GARMIN_PASSWORD, if not provided, will prompt securely)"
    )
    parser.add_argument(
        "-t", "--tokenstore",
        default=TOKEN_STORE,
        help=f"Token store location (default: {TOKEN_STORE})"
    )

    args = parser.parse_args()

    print("🏃 Garmin Connect FIT File Uploader")
    print("=========================================")

    if not args.email:
        print("❌ Error: Email not provided via -e/--email or GARMIN_EMAIL environment variable")
        sys.exit(1)

    print(f"\n👤 Email: {args.email}")

    if os.path.exists(args.tokenstore):
        password = args.password
    else:
        # Prompt for password only if no stored tokens exist
        password = args.password
        if not password:
            password = getpass.getpass("🔑 Garmin Connect password: ")

    upload_fit_files(args.folder, args.email, password, args.tokenstore)


if __name__ == "__main__":
    main()

"""
One-time helper to generate your YouTube OAuth2 Refresh Token.
Reads either `client_secret.json` or YOUTUBE_CLIENT_ID / YOUTUBE_CLIENT_SECRET from `.env`.
"""
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google_auth_oauthlib.flow import InstalledAppFlow

load_dotenv()
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def main() -> None:
    secret_file = Path("client_secret.json")
    if secret_file.exists():
        flow = InstalledAppFlow.from_client_secrets_file(str(secret_file), SCOPES)
        raw = json.loads(secret_file.read_text(encoding="utf-8"))
        client_info = raw.get("installed") or raw.get("web") or {}
        client_id = client_info.get("client_id", "")
        client_secret = client_info.get("client_secret", "")
    else:
        client_id = os.getenv("YOUTUBE_CLIENT_ID", "").strip()
        client_secret = os.getenv("YOUTUBE_CLIENT_SECRET", "").strip()
        if not (client_id and client_secret):
            print("ERROR: Provide client_secret.json or set YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET in .env.")
            return
        client_config = {
            "installed": {
                "client_id": client_id,
                "client_secret": client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": ["http://localhost"],
            }
        }
        flow = InstalledAppFlow.from_client_config(client_config, SCOPES)

    creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")

    print("\n=== Copy these into .env and GitHub Secrets ===")
    print(f"YOUTUBE_CLIENT_ID={client_id}")
    print(f"YOUTUBE_CLIENT_SECRET={client_secret}")
    print(f"YOUTUBE_REFRESH_TOKEN={creds.refresh_token}")


if __name__ == "__main__":
    main()

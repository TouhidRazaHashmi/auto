import time
from pathlib import Path
import requests
import config

GRAPH_BASE = "https://graph.facebook.com/v21.0"


def upload_to_instagram(video_path: Path, script_data: dict) -> str | None:
    """Publish the generated Reel to Instagram using official Resumable Upload (no external host needed)."""
    if not (config.IG_USER_ID and config.IG_ACCESS_TOKEN):
        print("[instagram] Skipping Instagram upload: credentials not configured.")
        return None

    hashtags = " ".join(script_data.get("hashtags", ["#Islam", "#Reels"]))
    caption = (
        f"{script_data.get('caption', '')}\n\n"
        f"Reference: {script_data.get('reference', '')}\n\n"
        f"{hashtags}"
    ).strip()

    # Step 1: Create resumable Reels media container
    print("[instagram] Creating resumable Reel container...")
    create_resp = requests.post(
        f"{GRAPH_BASE}/{config.IG_USER_ID}/media",
        data={
            "media_type": "REELS",
            "upload_type": "resumable",
            "caption": caption[:2200],
            "share_to_feed": "true",
            "access_token": config.IG_ACCESS_TOKEN,
        },
        timeout=60,
    )
    create_data = create_resp.json()
    if "id" not in create_data or "uri" not in create_data:
        raise RuntimeError(f"Instagram resumable container creation failed: {create_data}")

    creation_id = create_data["id"]
    upload_uri = create_data["uri"]
    file_size = video_path.stat().st_size

    # Step 2: Upload MP4 bytes directly to Meta's rupload server
    print("[instagram] Uploading Reel video bytes directly to Meta...")
    with open(video_path, "rb") as f:
        up_resp = requests.post(
            upload_uri,
            headers={
                "Authorization": f"OAuth {config.IG_ACCESS_TOKEN}",
                "offset": "0",
                "file_size": str(file_size),
            },
            data=f,
            timeout=180,
        )
    up_data = up_resp.json()
    if not up_data.get("success"):
        raise RuntimeError(f"Instagram binary upload failed: {up_data}")

    # Step 3: Poll container status until FINISHED
    for _ in range(36):
        time.sleep(5)
        status_resp = requests.get(
            f"{GRAPH_BASE}/{creation_id}",
            params={
                "fields": "status_code,status",
                "access_token": config.IG_ACCESS_TOKEN,
            },
            timeout=30,
        ).json()
        code = status_resp.get("status_code")
        print(f"[instagram] Processing status: {code}")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram processing error: {status_resp}")
    else:
        raise TimeoutError("Instagram media processing timed out.")

    # Step 4: Publish the Reel
    pub_resp = requests.post(
        f"{GRAPH_BASE}/{config.IG_USER_ID}/media_publish",
        data={
            "creation_id": creation_id,
            "access_token": config.IG_ACCESS_TOKEN,
        },
        timeout=60,
    ).json()
    if "id" not in pub_resp:
        raise RuntimeError(f"Instagram publish failed: {pub_resp}")

    media_id = pub_resp["id"]
    print(f"[instagram] Reel published successfully! Media ID: {media_id}")
    return media_id

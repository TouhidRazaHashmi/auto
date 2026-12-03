from pathlib import Path
import requests
import config

GRAPH_BASE = "https://graph.facebook.com/v21.0"


def _get_page_access_token(page_id: str, system_or_user_token: str) -> str:
    """Exchange a System User / User token for the Page Access Token."""
    resp = requests.get(
        f"{GRAPH_BASE}/{page_id}",
        params={"fields": "access_token", "access_token": system_or_user_token},
        timeout=30,
    )
    data = resp.json()
    if "access_token" not in data:
        raise RuntimeError(f"Failed to fetch Facebook Page access token: {data}")
    return data["access_token"]


def upload_to_facebook(video_path: Path, script_data: dict) -> str | None:
    """Publish the generated Reel to a Facebook Page via the official Page Reels API."""
    if not (config.FB_PAGE_ID and config.FB_ACCESS_TOKEN):
        print("[facebook] Skipping Facebook upload: credentials not configured.")
        return None

    page_token = _get_page_access_token(config.FB_PAGE_ID, config.FB_ACCESS_TOKEN)

    # Phase 1: Initialize upload session
    start_resp = requests.post(
        f"{GRAPH_BASE}/{config.FB_PAGE_ID}/video_reels",
        data={"upload_phase": "start", "access_token": page_token},
        timeout=30,
    )
    start_data = start_resp.json()
    if "video_id" not in start_data or "upload_url" not in start_data:
        raise RuntimeError(f"Facebook Reels start failed: {start_data}")

    video_id = start_data["video_id"]
    upload_url = start_data["upload_url"]
    file_size = video_path.stat().st_size

    # Phase 2: Binary upload to rupload.facebook.com
    print("[facebook] Uploading Reel video bytes...")
    with open(video_path, "rb") as f:
        up_resp = requests.post(
            upload_url,
            headers={
                "Authorization": f"OAuth {page_token}",
                "offset": "0",
                "file_size": str(file_size),
            },
            data=f,
            timeout=180,
        )
    up_data = up_resp.json()
    if not up_data.get("success"):
        raise RuntimeError(f"Facebook Reels binary upload failed: {up_data}")

    # Phase 3: Finish & publish Reel
    hashtags = " ".join(script_data.get("hashtags", ["#Islam", "#Reels"]))
    description = (
        f"{script_data.get('caption', '')}\n\n"
        f"Reference: {script_data.get('reference', '')}\n\n"
        f"{hashtags}"
    ).strip()

    finish_resp = requests.post(
        f"{GRAPH_BASE}/{config.FB_PAGE_ID}/video_reels",
        data={
            "upload_phase": "finish",
            "video_id": video_id,
            "video_state": "PUBLISHED",
            "description": description[:2200],
            "access_token": page_token,
        },
        timeout=60,
    )
    finish_data = finish_resp.json()
    if not finish_data.get("success"):
        raise RuntimeError(f"Facebook Reels publish failed: {finish_data}")

    print(f"[facebook] Reel published successfully! Video ID: {video_id}")
    return video_id

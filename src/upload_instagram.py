import os
import time
from pathlib import Path
import requests
import config

GRAPH_BASE = "https://graph.facebook.com/v21.0"


def _upload_temp_github_release(video_path: Path) -> tuple[str, dict | None]:
    """Upload video to a temporary GitHub Release to get a direct public HTTPS URL."""
    token = os.getenv("GITHUB_TOKEN", "").strip()
    repo = os.getenv("GITHUB_REPOSITORY", "").strip()
    if not (token and repo):
        return "", None

    tag = f"temp-ig-{int(time.time())}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }
    rel_resp = requests.post(
        f"https://api.github.com/repos/{repo}/releases",
        headers=headers,
        json={"tag_name": tag, "name": tag, "prerelease": True},
        timeout=30,
    )
    if rel_resp.status_code not in (200, 201):
        print(f"[instagram] Temp GitHub release failed: {rel_resp.text[:160]}")
        return "", None

    rel_data = rel_resp.json()
    upload_url = rel_data["upload_url"].split("{")[0]
    video_bytes = video_path.read_bytes()
    asset_resp = requests.post(
        f"{upload_url}?name={video_path.name}",
        headers={**headers, "Content-Type": "video/mp4"},
        data=video_bytes,
        timeout=120,
    )
    if asset_resp.status_code not in (200, 201):
        print(f"[instagram] Temp asset upload failed: {asset_resp.text[:160]}")
        _cleanup_github_release({"repo": repo, "release_id": rel_data["id"], "tag": tag, "token": token})
        return "", None

    download_url = asset_resp.json()["browser_download_url"]
    return download_url, {"repo": repo, "release_id": rel_data["id"], "tag": tag, "token": token}


def _cleanup_github_release(info: dict | None) -> None:
    if not info:
        return
    headers = {
        "Authorization": f"Bearer {info['token']}",
        "Accept": "application/vnd.github+json",
    }
    requests.delete(
        f"https://api.github.com/repos/{info['repo']}/releases/{info['release_id']}",
        headers=headers,
        timeout=20,
    )
    requests.delete(
        f"https://api.github.com/repos/{info['repo']}/git/refs/tags/{info['tag']}",
        headers=headers,
        timeout=20,
    )


def _poll_and_publish(creation_id: str) -> str:
    for _ in range(48):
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


def _upload_via_resumable(video_path: Path, caption: str) -> str:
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
    video_bytes = video_path.read_bytes()

    print("[instagram] Uploading Reel video bytes directly to Meta...")
    up_resp = requests.post(
        upload_uri,
        headers={
            "Authorization": f"OAuth {config.IG_ACCESS_TOKEN}",
            "offset": "0",
            "file_size": str(len(video_bytes)),
            "Content-Type": "application/octet-stream",
        },
        data=video_bytes,
        timeout=180,
    )
    up_data = up_resp.json()
    if not up_data.get("success"):
        raise RuntimeError(f"Instagram binary upload failed: {up_data}")

    return _poll_and_publish(creation_id)


def _upload_via_github_release(video_path: Path, caption: str) -> str:
    video_url, cleanup_info = _upload_temp_github_release(video_path)
    if not video_url:
        raise RuntimeError("No temporary GitHub Release URL available for Instagram fallback.")

    print("[instagram] Fallback: creating Reel container via GitHub Release URL...")
    try:
        create_resp = requests.post(
            f"{GRAPH_BASE}/{config.IG_USER_ID}/media",
            data={
                "media_type": "REELS",
                "video_url": video_url,
                "caption": caption[:2200],
                "share_to_feed": "true",
                "access_token": config.IG_ACCESS_TOKEN,
            },
            timeout=60,
        ).json()
        if "id" not in create_resp:
            raise RuntimeError(f"Instagram URL container failed: {create_resp}")
        return _poll_and_publish(create_resp["id"])
    finally:
        _cleanup_github_release(cleanup_info)


def _upload_via_litterbox(video_path: Path, caption: str) -> str:
    print("[instagram] Fallback: uploading to litterbox.catbox.moe (1h temp host)...")
    with open(video_path, "rb") as f:
        resp = requests.post(
            "https://litterbox.catbox.moe/resources/internals/api.php",
            headers={"User-Agent": "curl/8.0"},
            data={"reqtype": "fileupload", "time": "1h"},
            files={"fileToUpload": (video_path.name, f, "video/mp4")},
            timeout=120,
        )
    resp.raise_for_status()
    video_url = resp.text.strip()
    if not video_url.startswith("http"):
        raise RuntimeError(f"Unexpected litterbox response: {video_url}")

    print(f"[instagram] Creating Reel container via litterbox URL...")
    create_resp = requests.post(
        f"{GRAPH_BASE}/{config.IG_USER_ID}/media",
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption[:2200],
            "share_to_feed": "true",
            "access_token": config.IG_ACCESS_TOKEN,
        },
        timeout=60,
    ).json()
    if "id" not in create_resp:
        raise RuntimeError(f"Instagram litterbox container failed: {create_resp}")
    return _poll_and_publish(create_resp["id"])


def upload_to_instagram(video_path: Path, script_data: dict) -> str | None:
    """Publish the generated Reel to Instagram (resumable -> litterbox -> GitHub Release)."""
    if not (config.IG_USER_ID and config.IG_ACCESS_TOKEN):
        print("[instagram] Skipping Instagram upload: credentials not configured.")
        return None

    hashtags = " ".join(script_data.get("hashtags", ["#Islam", "#Reels"]))
    caption = (
        f"{script_data.get('caption', '')}\n\n"
        f"Reference: {script_data.get('reference', '')}\n\n"
        f"{hashtags}"
    ).strip()

    try:
        return _upload_via_resumable(video_path, caption)
    except Exception as exc1:
        print(f"[instagram] Resumable upload failed ({exc1}), trying litterbox...")
        try:
            return _upload_via_litterbox(video_path, caption)
        except Exception as exc2:
            print(f"[instagram] Litterbox failed ({exc2}), trying GitHub Release fallback...")
            return _upload_via_github_release(video_path, caption)

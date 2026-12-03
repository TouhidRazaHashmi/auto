from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import config


def upload_to_youtube(video_path: Path, script_data: dict) -> str | None:
    """Upload the generated Reel as a YouTube Short via YouTube Data API v3."""
    if not (
        config.YOUTUBE_CLIENT_ID
        and config.YOUTUBE_CLIENT_SECRET
        and config.YOUTUBE_REFRESH_TOKEN
    ):
        print("[youtube] Skipping YouTube upload: credentials not configured.")
        return None

    creds = Credentials(
        token=None,
        refresh_token=config.YOUTUBE_REFRESH_TOKEN,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=config.YOUTUBE_CLIENT_ID,
        client_secret=config.YOUTUBE_CLIENT_SECRET,
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    creds.refresh(Request())

    youtube = build("youtube", "v3", credentials=creds)

    title = script_data["title"].strip()
    if "#Shorts" not in title and len(title) <= 92:
        title = f"{title} #Shorts"
    title = title[:100]

    hashtags = " ".join(script_data.get("hashtags", ["#Islam", "#Shorts"]))
    description = (
        f"{script_data.get('caption', '')}\n\n"
        f"Reference: {script_data.get('reference', '')}\n\n"
        f"{hashtags}"
    ).strip()

    tags = [h.lstrip("#") for h in script_data.get("hashtags", [])]
    if "Shorts" not in tags:
        tags.append("Shorts")

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags[:15],
            "categoryId": "27",  # Education
        },
        "status": {
            "privacyStatus": config.YOUTUBE_PRIVACY_STATUS,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        chunksize=2 * 1024 * 1024,
        resumable=True,
    )

    print("[youtube] Uploading Short to YouTube...")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"[youtube] Upload progress: {int(status.progress() * 100)}%")

    video_id = response.get("id")
    print(f"[youtube] Uploaded successfully: https://youtube.com/shorts/{video_id}")
    return video_id

import base64
import io
import math
import random
import re
import time
import urllib.parse
from pathlib import Path
import requests
from PIL import Image, ImageDraw
from google import genai
from google.genai import types
import config


def _save_resized_image(raw_bytes: bytes, out_path: Path) -> bool:
    img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    # Center-crop to 9:16 aspect ratio before resizing so subjects aren't squished
    target_ratio = config.VIDEO_WIDTH / config.VIDEO_HEIGHT
    w, h = img.size
    current_ratio = w / h
    if current_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    elif current_ratio < target_ratio:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))

    img = img.resize((config.VIDEO_WIDTH, config.VIDEO_HEIGHT), Image.Resampling.LANCZOS)
    img.save(out_path, "JPEG", quality=92)
    return True


def _extract_stock_query(prompt: str) -> str:
    """Extract clean Islamic/nature search keywords from a detailed image prompt."""
    islamic_terms = [
        "mosque", "lantern", "desert", "quran", "starry", "sunrise", "sunset",
        "ocean", "mountain", "crescent", "archway", "courtyard", "candle", "sky",
        "minaret", "clouds", "olive", "trees", "rain", "moon", "night",
    ]
    lower = prompt.lower()
    found = [t for t in islamic_terms if re.search(rf"\b{t}\b", lower)]
    if found:
        return " ".join(found[:3])
    return "mosque lantern night sky"


def _generate_cloudflare_flux(prompt: str, out_path: Path) -> bool:
    """Generate AI art via Cloudflare Workers AI free tier (@cf/black-forest-labs/flux-1-schnell)."""
    if not (config.CF_ACCOUNT_ID and config.CF_API_TOKEN):
        return False
    url = (
        f"https://api.cloudflare.com/client/v4/accounts/{config.CF_ACCOUNT_ID}"
        f"/ai/run/@cf/black-forest-labs/flux-1-schnell"
    )
    headers = {"Authorization": f"Bearer {config.CF_API_TOKEN}"}
    try:
        resp = requests.post(
            url,
            headers=headers,
            json={"prompt": prompt, "steps": 4},
            timeout=60,
        )
        if resp.status_code == 200:
            ctype = resp.headers.get("content-type", "")
            if "application/json" in ctype:
                b64_img = resp.json().get("result", {}).get("image")
                if b64_img:
                    return _save_resized_image(base64.b64decode(b64_img), out_path)
            elif len(resp.content) > 10_000:
                return _save_resized_image(resp.content, out_path)
        else:
            print(f"[visuals] Cloudflare AI error {resp.status_code}: {resp.text[:160]}")
    except Exception as exc:
        print(f"[visuals] Cloudflare AI failed: {exc}")
    return False


def _generate_gemini_image(prompt: str, out_path: Path) -> bool:
    """Generate a 9:16 scene image using Google Gemini (Nano Banana / Flash Image)."""
    if not config.GEMINI_API_KEY:
        return False
    client = genai.Client(api_key=config.GEMINI_API_KEY)
    for model_name in (
        "gemini-nano-banana-2.1",
        "gemini-3.1-flash-lite-image",
        "gemini-2.5-flash-image",
    ):
        try:
            resp = client.models.generate_content(
                model=model_name,
                contents=f"Generate a vertical 9:16 illustration: {prompt}",
                config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
            for part in resp.candidates[0].content.parts:
                if part.inline_data and part.inline_data.data:
                    return _save_resized_image(part.inline_data.data, out_path)
        except Exception as exc:
            print(f"[visuals] Gemini image ({model_name}) unavailable: {str(exc)[:120]}")
    return False


def _download_pollinations(prompt: str, out_path: Path, seed: int) -> bool:
    encoded = urllib.parse.quote(prompt, safe="")
    url = (
        f"https://image.pollinations.ai/prompt/{encoded}"
        f"?width={config.VIDEO_WIDTH}&height={config.VIDEO_HEIGHT}"
        f"&model=flux&nologo=true&seed={seed}"
    )
    for attempt in range(2):
        try:
            resp = requests.get(url, timeout=45)
            if resp.status_code == 200 and len(resp.content) > 10_000:
                return _save_resized_image(resp.content, out_path)
        except Exception as exc:
            print(f"[visuals] Pollinations attempt {attempt + 1} failed: {exc}")
        time.sleep(2)
    return False


def _download_pexels(prompt: str, out_path: Path, scene_idx: int) -> bool:
    """Fetch a free vertical HD photo from Pexels API."""
    if not config.PEXELS_API_KEY:
        return False
    query = _extract_stock_query(prompt)
    try:
        resp = requests.get(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": config.PEXELS_API_KEY},
            params={"query": query, "orientation": "portrait", "per_page": 10},
            timeout=25,
        )
        photos = resp.json().get("photos", []) if resp.status_code == 200 else []
        if photos:
            photo = photos[scene_idx % len(photos)]
            img_url = photo["src"].get("large2x") or photo["src"].get("original")
            img_resp = requests.get(img_url, timeout=30)
            if img_resp.status_code == 200:
                return _save_resized_image(img_resp.content, out_path)
    except Exception as exc:
        print(f"[visuals] Pexels failed: {exc}")
    return False


def _download_pixabay(prompt: str, out_path: Path, scene_idx: int) -> bool:
    """Fetch a free vertical HD photo from Pixabay API."""
    if not config.PIXABAY_API_KEY:
        return False
    query = _extract_stock_query(prompt)
    try:
        for q in (query, query.split()[0]):
            resp = requests.get(
                "https://pixabay.com/api/",
                params={
                    "key": config.PIXABAY_API_KEY,
                    "q": q,
                    "orientation": "vertical",
                    "image_type": "photo",
                    "per_page": 10,
                    "safesearch": "true",
                },
                timeout=25,
            )
            hits = resp.json().get("hits", []) if resp.status_code == 200 else []
            if hits:
                hit = hits[scene_idx % len(hits)]
                img_url = hit.get("largeImageURL") or hit.get("webformatURL")
                img_resp = requests.get(img_url, timeout=30)
                if img_resp.status_code == 200:
                    return _save_resized_image(img_resp.content, out_path)
    except Exception as exc:
        print(f"[visuals] Pixabay failed: {exc}")
    return False


def _generate_fallback_islamic_art(out_path: Path, seed: int) -> None:
    """Create a serene procedural 9:16 Islamic geometric & starry sky artwork if APIs fail."""
    rng = random.Random(seed)
    w, h = config.VIDEO_WIDTH, config.VIDEO_HEIGHT
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)

    palettes = [
        ((10, 18, 38), (32, 54, 92), (184, 134, 58)),
        ((14, 24, 28), (24, 62, 64), (196, 152, 74)),
        ((22, 14, 34), (58, 34, 72), (212, 162, 82)),
    ]
    top_c, mid_c, bot_c = rng.choice(palettes)

    for y in range(h):
        t = y / h
        if t < 0.65:
            k = t / 0.65
            c = tuple(int(top_c[i] + (mid_c[i] - top_c[i]) * k) for i in range(3))
        else:
            k = (t - 0.65) / 0.35
            c = tuple(int(mid_c[i] + (bot_c[i] - mid_c[i]) * k) for i in range(3))
        draw.line([(0, y), (w, y)], fill=c)

    for _ in range(140):
        sx = rng.randint(0, w)
        sy = rng.randint(0, int(h * 0.65))
        r = rng.choice([1, 1, 2, 3])
        brightness = rng.randint(170, 255)
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(brightness, brightness, 220))

    cx, cy = w // 2, int(h * 0.44)
    radius = 240
    for angle_offset in (0, 45):
        pts = []
        for i in range(4):
            ang = math.radians(angle_offset + i * 90)
            pts.append((cx + radius * math.cos(ang), cy + radius * math.sin(ang)))
        draw.polygon(pts, outline=(230, 190, 110), width=4)

    img.save(out_path, "JPEG", quality=92)


def generate_scene_images(scenes: list[dict]) -> list[Path]:
    """Generate or fetch vertical 1080x1920 artwork for each scene."""
    image_paths = []
    base_seed = int(time.time()) % 100_000
    for idx, scene in enumerate(scenes, start=1):
        out_path = config.TEMP_DIR / f"scene_{idx}.jpg"
        prompt = scene["image_prompt"]
        seed = base_seed + idx * 17

        print(f"[visuals] Generating image for scene {idx}/{len(scenes)}...")
        ok = _generate_cloudflare_flux(prompt, out_path)
        if not ok:
            ok = _generate_gemini_image(prompt, out_path)
        if not ok:
            ok = _download_pollinations(prompt, out_path, seed)
        if not ok:
            ok = _download_pexels(prompt, out_path, idx)
        if not ok:
            ok = _download_pixabay(prompt, out_path, idx)
        if not ok:
            print(f"[visuals] Using procedural Islamic art fallback for scene {idx}.")
            _generate_fallback_islamic_art(out_path, seed)

        image_paths.append(out_path)
    return image_paths

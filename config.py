import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "temp"
ASSETS_DIR = BASE_DIR / "assets"
HISTORY_FILE = BASE_DIR / "history.json"

OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)
ASSETS_DIR.mkdir(exist_ok=True)

# Video specs (9:16 vertical for YouTube Shorts & Instagram Reels)
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30

# Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

# Optional image providers (Cloudflare Workers AI, Hugging Face, Pexels, Pixabay)
CF_ACCOUNT_ID = os.getenv("CF_ACCOUNT_ID", "").strip()
CF_API_TOKEN = os.getenv("CF_API_TOKEN", "").strip()
HF_API_TOKEN = os.getenv("HF_API_TOKEN", "").strip()
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "").strip()
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "").strip()

# Voiceover (AI TTS by default for 100% Content-ID safety; set QARI_RECITER to opt into external Qari MP3s)
TTS_VOICE = os.getenv("TTS_VOICE", "en-US-AndrewMultilingualNeural").strip()
TTS_ARABIC_VOICE = os.getenv("TTS_ARABIC_VOICE", "ar-SA-HamedNeural").strip()
TTS_RATE = os.getenv("TTS_RATE", "+0%").strip()
QARI_RECITER = os.getenv("QARI_RECITER", "none").strip()

# YouTube
YOUTUBE_CLIENT_ID = os.getenv("YOUTUBE_CLIENT_ID", "").strip()
YOUTUBE_CLIENT_SECRET = os.getenv("YOUTUBE_CLIENT_SECRET", "").strip()
YOUTUBE_REFRESH_TOKEN = os.getenv("YOUTUBE_REFRESH_TOKEN", "").strip()
YOUTUBE_PRIVACY_STATUS = os.getenv("YOUTUBE_PRIVACY_STATUS", "public").strip()

# Instagram
IG_USER_ID = os.getenv("IG_USER_ID", "").strip()
IG_ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN", "").strip()

# Facebook Page Reels
FB_PAGE_ID = os.getenv("FB_PAGE_ID", "").strip()
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN", "").strip() or IG_ACCESS_TOKEN

# Feature flags
UPLOAD_TO_YOUTUBE = os.getenv("UPLOAD_TO_YOUTUBE", "true").lower() == "true"
UPLOAD_TO_INSTAGRAM = os.getenv("UPLOAD_TO_INSTAGRAM", "true").lower() == "true"
UPLOAD_TO_FACEBOOK = os.getenv("UPLOAD_TO_FACEBOOK", "true").lower() == "true"

# Rotating Islamic content categories
CATEGORIES = [
    "dua",
    "hadith",
    "prophet_story",
    "sahaba_story",
    "quran_tafsir",
    "islamic_qa",
]

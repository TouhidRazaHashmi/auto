# Automated Islamic AI Reel & Short System (100% Free)

Fully automated daily pipeline that generates respectful, cinematic **Islamic Reels & YouTube Shorts** (Duas, Hadiths, Stories of Prophets & Sahabas, Quran Tafsir, Islamic Q&A) and publishes them every day via **GitHub Actions** at **$0 cost**.

## Architecture (100% Free Stack)
- **Script & Citations**: Google Gemini API Free Tier (`gemini-2.5-flash`) with topic-deduplication via `history.json`.
- **Voiceover & Word Timestamps**: `edge-tts` (free Microsoft neural TTS, no API key required).
- **Cinematic Scene Art**: Pollinations.ai (`flux` model, free, no key) + optional Hugging Face free fallback + procedural Islamic geometric art fallback.
- **Animation & Captions**: FFmpeg Ken Burns motion, top category/reference badge, Quran/Hadith quote card, word-by-word highlighted captions, and a copyright-free ambient harmonic pad.
- **Auto-Upload**:
  - **YouTube Shorts**: Official YouTube Data API v3 (10,000 free quota units/day).
  - **Instagram Reels**: Official Instagram Graph API (temporarily hosts the MP4 on a GitHub Release during upload, then deletes it).
- **Daily Scheduler**: GitHub Actions (`0 12 * * *` UTC) — runs in the cloud even when your PC is off.

---

## One-Time Setup (15 Minutes)

### 1. Get a Free Gemini API Key
1. Go to [Google AI Studio](https://aistudio.google.com/apikey) and create a free API key.
2. Save it as `GEMINI_API_KEY`.

### 2. Set Up YouTube Shorts Auto-Upload (Free)
1. Go to [Google Cloud Console](https://console.cloud.google.com/), create a project, and enable **YouTube Data API v3**.
2. Configure the **OAuth consent screen** (External -> add your Google account as a Test User, or publish the app so refresh tokens don't expire after 7 days).
3. Go to **Credentials -> Create Credentials -> OAuth client ID -> Desktop app** and download the JSON as `client_secret.json` in this folder.
4. Run locally:
   ```powershell
   pip install -r requirements.txt
   python setup_youtube_auth.py
   ```
5. Save `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, and `YOUTUBE_REFRESH_TOKEN`.

### 3. Set Up Instagram Reels Auto-Upload (Free)
1. Switch your Instagram account to **Professional (Creator or Business)** and link it to a **Facebook Page**.
2. Create a free app at [Meta for Developers](https://developers.facebook.com/), add **Instagram Graph API**, and generate a **Long-Lived User Access Token** (60 days, or System User Token that never expires) with permissions:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_read_engagement`
3. Get your Instagram Business Account ID (`IG_USER_ID`) and save `IG_ACCESS_TOKEN`.

### 4. Push to GitHub & Add Secrets
1. Create a new GitHub repository and push this folder.
2. Go to **Settings -> Secrets and variables -> Actions -> New repository secret** and add:
   - `GEMINI_API_KEY`
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`
   - `IG_USER_ID`
   - `IG_ACCESS_TOKEN`
3. Go to the **Actions** tab -> **Daily Islamic AI Reel** -> **Run workflow** to test immediately!

---

## Local Testing (Dry Run)
```powershell
pip install -r requirements.txt
copy .env.example .env
# Add GEMINI_API_KEY in .env
python main.py --dry-run
```
Your generated video will be saved to `output/reel.mp4`.

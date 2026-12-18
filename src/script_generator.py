import json
import time
from datetime import datetime, timezone
from google import genai
from google.genai import types
import config


CATEGORY_DESCRIPTIONS = {
    "dua": "An authentic daily Dua from the Quran or Sunnah (Hisn al-Muslim), with its Arabic/transliteration, meaning, and when/why to recite it.",
    "hadith": "An authentic Hadith (from Sahih al-Bukhari, Sahih Muslim, or Riyadh as-Salihin) with a vivid story or practical life lesson.",
    "prophet_story": "A powerful, inspiring moment from the life of a Prophet (e.g., Musa, Ibrahim, Yusuf, Yunus, Nuh, Dawud, Sulayman, or Muhammad SAW) with its Quranic lesson.",
    "sahaba_story": "An inspiring story of a Sahaba or Sahabiyyah (e.g., Abu Bakr, Umar, Uthman, Ali, Bilal, Khadijah, Aisha, Khalid ibn al-Walid) and what it teaches us today.",
    "quran_tafsir": "A deep, comforting Tafsir (explanation) of a specific Quranic verse (Surah and Ayah) that speaks to the heart and modern struggles.",
    "islamic_qa": "A common, thought-provoking Islamic question (e.g., about prayer, patience, rizq, forgiveness, qadr, or intention) answered clearly with Quran & Hadith evidence.",
}


def load_history() -> dict:
    if config.HISTORY_FILE.exists():
        try:
            return json.loads(config.HISTORY_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"last_category_index": -1, "used_topics": []}


def save_history(history: dict, topic: str, category: str) -> None:
    used = history.get("used_topics", [])
    used.append({
        "topic": topic,
        "category": category,
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    })
    # Keep last 200 entries so history.json stays lightweight
    history["used_topics"] = used[-200:]
    config.HISTORY_FILE.write_text(
        json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def pick_next_category(history: dict) -> tuple[str, int]:
    idx = (history.get("last_category_index", -1) + 1) % len(config.CATEGORIES)
    return config.CATEGORIES[idx], idx


def generate_islamic_script(category_override: str | None = None) -> tuple[dict, dict, int]:
    """Generate a structured Islamic Reel/Short script using Google Gemini API (Free Tier)."""
    if not config.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set. Add it to .env or GitHub Secrets.")

    history = load_history()
    if category_override and category_override in CATEGORY_DESCRIPTIONS:
        category = category_override
        next_idx = config.CATEGORIES.index(category)
    else:
        category, next_idx = pick_next_category(history)

    recent_topics = [item["topic"] for item in history.get("used_topics", [])[-40:]]
    recent_str = ", ".join(recent_topics) if recent_topics else "None yet"

    prompt = f"""
You are an expert Islamic content creator and storyteller making a viral, deeply moving, 40-50 second animated YouTube Short & Instagram Reel.

Category for today: {category.upper()}
Category guidance: {CATEGORY_DESCRIPTIONS[category]}

Previously covered topics (DO NOT repeat these): {recent_str}

Requirements:
1. Authenticity: Only use authentic Quranic verses (with Surah name and Ayah number) or authentic Hadiths (with collection name like Sahih al-Bukhari, Sahih Muslim, Sunan al-Tirmidhi).
2. Arabic Recitation & Captions (IMPORTANT):
   - Whenever the Reel quotes a Dua or a Quranic verse (and optionally key short Hadith phrases), you MUST include:
     a) `arabic_recitation`: the exact, authentic Arabic text with full tashkeel/diacritics so it is recited in Arabic and shown as Arabic captions on screen.
     b) `arabic_transliteration`: clear, easy-to-read Romanized pronunciation (e.g. "Rabbana la tuzigh qulubana...") so viewers who cannot read Arabic script can recite along!
     c) `quran_ref`: if `arabic_recitation` is a Quranic verse (or up to 3 consecutive verses), provide the exact `"SurahNumber:AyahNumber"` or `"SurahNumber:StartAyah-EndAyah"` (e.g. `"3:8"` or `"94:5-6"`) and ensure `arabic_recitation` contains the COMPLETE ayah(s) so authentic Qari audio matches the text. For non-Quranic Arabic (such as a Dua from Hadith/Hisn al-Muslim) or English-only scenes, set `quran_ref` to `""`.
   - In that scene's `narration`, provide the clear English meaning/explanation (do NOT repeat the transliteration in `narration` when `arabic_recitation` is provided).
   - For scenes that are purely storytelling or English commentary, set `arabic_recitation`, `arabic_transliteration`, and `quran_ref` to `""`.
   - In `narration`, NEVER use abbreviations (`SAW`, `PBUH`, `AS`, `RA`, `SWT`, `ﷺ`) or Arabic honorific transliterations (`Sallallahu...`, `Radiyallahu...`, `Alayhis salam`) — always use natural, respectful English phrases:
     - Prophet Muhammad or any other Prophet: `"peace be upon him"`
     - Single male companion (Abu Bakr, Umar, Uthman, Ali, Bilal, etc.): `"may Allah be pleased with him"`
     - Single female companion (Khadijah, Aisha, Fatimah, etc.): `"may Allah be pleased with her"`
     - Two companions (e.g., Abdullah ibn Abbas, Abdullah ibn Umar, Hasan and Husayn): `"may Allah be pleased with both of them"`
     - Multiple companions: `"may Allah be pleased with them"`
3. Structure & Pacing:
   - Total spoken narration across all scenes (Arabic + English combined) should take about 40-52 seconds (keep English narration around 75-110 words).
   - Start Scene 1 with a strong, respectful 1-sentence hook that stops scrolling.
   - Include 5 or 6 scenes total.
   - End with a heartfelt takeaway or short reminder/dua.
4. Visuals (CRITICAL):
   - Every scene needs a detailed `image_prompt` for an AI image generator in vertical 9:16 cinematic animated style (e.g., stylized painterly animation, Pixar/Ghibli-inspired lighting, golden hour desert, glowing brass lantern, ancient Islamic courtyard, starry night sky, serene mosque arches, dramatic clouds, calm ocean).
   - NEVER depict the face or figure of Allah, Prophet Muhammad (SAW), or any Prophet. Use symbolic, atmospheric, environmental, or silhouette-from-afar/light-based storytelling instead (e.g. glowing lantern, desert caravan at dusk, parting waves, open Quran under warm light).
5. On-screen reference card:
   - Provide `reference` (e.g., "Surah Ash-Sharh 94:5-6" or "Sahih al-Bukhari 6412") and `verse_or_hadith_snippet` (short English quote, max 18 words) to display cleanly on screen during the key scene.

   - Also include a top-level `"tts_phonetics"` dictionary mapping any uncommon Arabic word, Surah title, scholar name, or Islamic term used in `narration` (that is not everyday English) to a single hyphenated syllable-by-syllable phonetic spelling (e.g., `"Al-Mutaffifin": "Al-Moo-taf-fi-feen"`, `"Hudhayfah": "Hoo-thai-fa"`, `"Khushu": "Khoo-shoo"`) so the English TTS narrator pronounces every Arabic word clearly.

Return ONLY valid JSON matching this exact schema:
{{
  "topic": "Short unique topic identifier (3-6 words)",
  "category": "{category}",
  "title": "Catchy YouTube Short title under 70 chars (include #Shorts at end)",
  "caption": "Engaging Instagram & YouTube description (2-3 sentences + source citation + call to action)",
  "hashtags": ["#Islam", "#IslamicReminder", "#Quran", "#Hadith", "#Shorts", "#Reels"],
  "reference": "Surah Name X:Y or Hadith Collection",
  "verse_or_hadith_snippet": "Short key quote (max 18 words)",
  "tts_phonetics": {{"OptionalRareArabicWord": "Pho-ne-tic-Spel-ling"}},
  "scenes": [
    {{
      "scene_number": 1,
      "arabic_recitation": "Optional exact Arabic verse/dua with tashkeel (or empty string if English-only scene)",
      "arabic_transliteration": "Optional Romanized pronunciation for non-Arabic readers (or empty string)",
      "quran_ref": "Optional Surah:Ayah like 3:8 or 94:5-6 (or empty string if not a Quran verse)",
      "narration": "Spoken English narration for this scene (12-22 words).",
      "image_prompt": "Vertical 9:16 cinematic stylized 2D/3D animation art, ..., warm golden volumetric lighting, ultra detailed, no text, no watermark",
      "show_reference_card": false
    }}
  ]
}}
"""

    client = genai.Client(api_key=config.GEMINI_API_KEY)
    models_to_try = []
    for m in [
        config.GEMINI_MODEL,
        "gemini-3.5-flash",
        "gemini-3.1-flash-lite",
        "gemini-3.6-flash",
        "gemini-3.7-flash",
    ]:
        if m and m not in models_to_try:
            models_to_try.append(m)

    response = None
    last_err = None
    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.8,
                ),
            )
            if model_name != config.GEMINI_MODEL:
                print(f"[script] Used fallback model: {model_name}")
            break
        except Exception as exc:
            last_err = exc
            print(f"[script] Model {model_name} unavailable ({str(exc)[:100]}), trying next...")
            time.sleep(1.5)

    if response is None:
        raise last_err

    raw_text = response.text.strip()
    script_data = json.loads(raw_text)

    if not script_data.get("scenes"):
        raise ValueError("Gemini returned empty scenes list.")

    return script_data, history, next_idx

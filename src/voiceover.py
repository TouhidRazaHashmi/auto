import asyncio
import re
import subprocess
import time
from pathlib import Path
import edge_tts
from gtts import gTTS
import imageio_ffmpeg
import requests
import config

_ABBREVIATION_PATTERNS = [
    (re.compile(r"ﷺ"), "Sallallahu ta'ala alayhi wa sallam"),
    (re.compile(r"\(\s*(?:SAW|S\.A\.W\.?|PBUH|P\.B\.U\.H\.?)\s*\)|\b(?:SAW|PBUH)\b", re.I), "Sallallahu ta'ala alayhi wa sallam"),
    (re.compile(r"\(\s*(?:SWT|S\.W\.T\.?)\s*\)|\bSWT\b", re.I), "Subhanahu wa Ta'ala"),
    (re.compile(r"\(\s*(?:RA|R\.A\.?)\s*\)", re.I), "Radiyallahu ta'ala anhum"),
    (re.compile(r"\(\s*(?:AS|A\.S\.?)\s*\)", re.I), "Alayhis salam"),
]

# 1-word-to-1-word phonetic replacements applied only to TTS audio input so
# on-screen captions keep standard spelling and word timings stay aligned.
_TTS_PHONETIC_MAP = {
    "ibrahim": "Eebraaheem",
    "musa": "Moosaa",
    "isa": "Eesaa",
    "yusuf": "Yoosuf",
    "yunus": "Yoonus",
    "nuh": "Nooh",
    "dawud": "Daawood",
    "sulayman": "Sulaimaan",
    "ayyub": "Ayyoob",
    "yaqub": "Yaqoob",
    "ya'qub": "Yaqoob",
    "ismail": "Ismaa-eel",
    "isma'il": "Ismaa-eel",
    "ishaq": "Is-haaq",
    "zakariya": "Zakariyya",
    "yahya": "Yahyaa",
    "adam": "Aadam",
    "hud": "Hood",
    "salih": "Saalih",
    "shuayb": "Shu-aib",
    "shu'ayb": "Shu-aib",
    "lut": "Loot",
    "idris": "Idrees",
    "luqman": "Luqmaan",
    "dhul-qarnayn": "Thool-Qarnain",
    "abu": "Aboo",
    "ali": "Alee",
    "umar": "Oomar",
    "uthman": "Oothmaan",
    "aisha": "Aa-eesha",
    "aishah": "Aa-eesha",
    "a'isha": "Aa-eesha",
    "khadijah": "Khadeeja",
    "khadija": "Khadeeja",
    "bilal": "Bilaal",
    "khalid": "Khaalid",
    "salman": "Salmaan",
    "fatimah": "Faatima",
    "fatima": "Faatima",
    "hasan": "Hassan",
    "husayn": "Hussain",
    "hussein": "Hussain",
    "zayd": "Zaid",
    "muadh": "Moo-aath",
    "mu'adh": "Moo-aath",
    "hurayrah": "Hooraira",
    "abbas": "Abbaas",
    "masud": "Mas-ood",
    "mas'ud": "Mas-ood",
    "asiyah": "Aasiya",
    "hajar": "Haajar",
    "sumayyah": "Soomayya",
    "safiyyah": "Safiyya",
    "jibril": "Jibreel",
    "mikail": "Meekaa-eel",
    "mika'il": "Meekaa-eel",
    "al-khattab": "Al-Khattaab",
    "al-walid": "Al-Waleed",
    "al-farisi": "Al-Faarisee",
    "al-bukhari": "Al-Bookhaaree",
    "bukhari": "Bookhaaree",
    "tirmidhi": "Tirmithee",
    "al-tirmidhi": "At-Tirmithee",
    "nawawi": "Nawawee",
    "an-nawawi": "An-Nawawee",
    "qurtubi": "Qurtoobee",
    "al-qurtubi": "Al-Qurtoobee",
    "kathir": "Katheer",
    "taymiyyah": "Taymiyya",
    "albani": "Albaanee",
    "al-albani": "Al-Albaanee",
    "sahaba": "Sahaaba",
    "sahabiyyah": "Sahaabiyya",
    "dua": "doo-aa",
    "duas": "doo-aas",
    "salah": "salaah",
    "salat": "salaat",
    "zakah": "zakaah",
    "zakat": "zakaat",
    "sadaqah": "sadaqa",
    "rizq": "rizk",
    "qadr": "qadar",
    "taqwa": "taqwaa",
    "tawakkul": "tawak-kul",
    "shukr": "shookr",
    "dhikr": "zikr",
    "istighfar": "istighfaar",
    "jannah": "Janna",
    "dunya": "doonya",
    "akhirah": "aakhira",
    "barakah": "baraka",
    "sunnah": "soonnah",
    "hadith": "hadeeth",
    "hadiths": "hadeeths",
    "surah": "Soora",
    "ayah": "aaya",
    "ayat": "aayaat",
    "tafsir": "tafseer",
    "ummah": "oomma",
    "iman": "eemaan",
    "ihsan": "ihsaan",
    "quran": "Qur-aan",
    "qur'an": "Qur-aan",
    "makkah": "Makka",
    "madinah": "Madeena",
    "qiyamah": "Qiyaama",
    "shaytan": "Shaytaan",
    "qari": "qaaree",
    "ameen": "aa-meen",
    "subhanallah": "Soobhaan-Allaah",
    "alhamdulillah": "Alhamdoo-lillaah",
    "bismillah": "Bismillaah",
    "inshaallah": "Inshaa-Allaah",
    "mashaallah": "Maashaa-Allaah",
    "astaghfirullah": "Astaghfiroo-llaah",
    "subhanahu": "Soobhaanahoo",
    "ta'ala": "Ta-aalaa",
    "taala": "Ta-aalaa",
    "tala": "Ta-aalaa",
    "sallallahu": "Sal-lal-laahoo",
    "salallahu": "Sal-lal-laahoo",
    "sallallaahu": "Sal-lal-laahoo",
    "sallah": "Sal-laa",
    "alayhi": "a-lai-hee",
    "alaihi": "a-lai-hee",
    "alayhis": "a-lai-his",
    "alaihis": "a-lai-his",
    "alayha": "a-lai-haa",
    "alaiha": "a-lai-haa",
    "alayhim": "a-lai-him",
    "alaihim": "a-lai-him",
    "wasallam": "wa-sal-lam",
    "wasalam": "wa-sal-lam",
    "sallam": "sal-lam",
    "salam": "sa-laam",
    "salaam": "sa-laam",
    "as-salam": "as-sa-laam",
    "radiyallahu": "Ra-dee-yal-laahoo",
    "radhiyallahu": "Ra-dee-yal-laahoo",
    "raziallahu": "Ra-zee-yal-laahoo",
    "razi": "Ra-zee",
    "allahu": "Al-laahoo",
    "allahu-tala": "Al-laahoo-Ta-aalaa",
    "allahu-ta'ala": "Al-laahoo-Ta-aalaa",
    "anhu": "an-hoo",
    "anha": "an-haa",
    "anhuma": "an-hoo-maa",
    "anhum": "an-hoom",
    "anhunna": "an-hoon-naa",
    "azza": "Az-za",
    "jall": "Jal",
}


def get_audio_duration(audio_path: Path) -> float:
    """Get exact duration of an audio file in seconds using ffmpeg."""
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ffmpeg_exe, "-i", str(audio_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", proc.stderr)
    if not match:
        return 5.0
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


async def _synthesize_edge(text: str, out_path: Path, voice: str, rate: str) -> list[dict]:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, boundary="WordBoundary")
    word_timings = []
    with open(out_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 10_000_000.0
                dur = chunk["duration"] / 10_000_000.0
                word_timings.append({
                    "word": chunk["text"],
                    "start": start,
                    "end": start + dur,
                })
    return word_timings


def _synthesize_gtts(text: str, out_path: Path, lang: str = "en") -> None:
    """Reliable HTTPS fallback TTS when Edge-TTS WebSocket is blocked on cloud IPs."""
    raw_mp3 = out_path.with_name(out_path.stem + "_raw.mp3")
    tts = gTTS(text=text, lang=lang, slow=False)
    tts.save(str(raw_mp3))

    # Slightly speed up English gTTS (1.10x) for natural Shorts pacing
    tempo = "1.10" if lang == "en" else "1.0"
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [
            ffmpeg_exe, "-y",
            "-i", str(raw_mp3),
            "-filter:a", f"atempo={tempo}",
            "-c:a", "libmp3lame",
            "-b:a", "192k",
            str(out_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    raw_mp3.unlink(missing_ok=True)


def _synthesize_with_fallback(
    text: str, out_path: Path, voices: list[str], rate: str, lang: str
) -> list[dict]:
    for voice in voices:
        for attempt in range(2):
            try:
                timings = asyncio.run(_synthesize_edge(text, out_path, voice, rate))
                if out_path.exists() and out_path.stat().st_size > 1000:
                    return timings
            except Exception as exc:
                print(f"[voiceover] Edge-TTS ({voice}, try {attempt + 1}) failed: {str(exc)[:120]}")
                time.sleep(1.5)

    print(f"[voiceover] Falling back to gTTS (lang={lang})...")
    _synthesize_gtts(text, out_path, lang=lang)
    return []


def _fallback_word_timings(text: str, duration: float) -> list[dict]:
    words = text.split()
    if not words:
        return []
    step = duration / len(words)
    return [
        {"word": w, "start": i * step, "end": (i + 1) * step}
        for i, w in enumerate(words)
    ]


def _prepare_tts_narration(text: str) -> tuple[str, str]:
    """Return (clean_display_text, tts_spoken_text) with 1-to-1 aligned words."""
    display_text = text.strip()
    for pattern, replacement in _ABBREVIATION_PATTERNS:
        display_text = pattern.sub(replacement, display_text)
    display_text = re.sub(r"\s+", " ", display_text).strip()

    spoken_tokens = []
    for token in display_text.split():
        m = re.match(r"^([^\w']*)(.*?)([^\w']*)$", token)
        if not m:
            spoken_tokens.append(token)
            continue
        prefix, core, suffix = m.groups()
        key = core.lower()
        if key in _TTS_PHONETIC_MAP:
            spoken_core = _TTS_PHONETIC_MAP[key]
        elif key.endswith("'s") and key[:-2] in _TTS_PHONETIC_MAP:
            spoken_core = f"{_TTS_PHONETIC_MAP[key[:-2]]}'s"
        else:
            spoken_core = core
        spoken_tokens.append(f"{prefix}{spoken_core}{suffix}")

    return display_text, " ".join(spoken_tokens)


def _align_word_timings(display_text: str, raw_timings: list[dict], duration: float) -> list[dict]:
    """Map TTS WordBoundary timings back onto clean display words."""
    display_words = display_text.split()
    if not display_words:
        return []
    if raw_timings and len(raw_timings) == len(display_words):
        return [
            {"word": dw, "start": t["start"], "end": t["end"]}
            for dw, t in zip(display_words, raw_timings)
        ]
    if raw_timings:
        start = raw_timings[0]["start"]
        end = max(raw_timings[-1]["end"], start + 0.2)
        step = (end - start) / len(display_words)
        return [
            {"word": dw, "start": start + i * step, "end": start + (i + 1) * step}
            for i, dw in enumerate(display_words)
        ]
    return _fallback_word_timings(display_text, duration)


def _parse_quran_ref(ref_str: str) -> tuple[int, int, int] | None:
    """Parse '3:8' or '94:5-6' into (surah, start_ayah, end_ayah), max 4 ayahs."""
    if not ref_str:
        return None
    m = re.search(r"(\d{1,3})\s*:\s*(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?", ref_str)
    if not m:
        return None
    surah = int(m.group(1))
    start_ayah = int(m.group(2))
    end_ayah = int(m.group(3)) if m.group(3) else start_ayah
    if not (1 <= surah <= 114 and 1 <= start_ayah <= end_ayah <= 286):
        return None
    if (end_ayah - start_ayah) > 3:
        return None
    return surah, start_ayah, end_ayah


def _download_ayah_mp3(surah: int, ayah: int, out_path: Path) -> bool:
    """Download a single Quran ayah MP3 from EveryAyah, falling back to AlQuran Cloud."""
    reciter = config.QARI_RECITER or "Alafasy_128kbps"
    everyayah_url = f"https://everyayah.com/data/{reciter}/{surah:03d}{ayah:03d}.mp3"
    try:
        resp = requests.get(everyayah_url, timeout=20)
        if resp.status_code == 200 and len(resp.content) > 2000:
            out_path.write_bytes(resp.content)
            return True
    except Exception as exc:
        print(f"[voiceover] EveryAyah download failed ({surah}:{ayah}): {str(exc)[:100]}")

    try:
        meta = requests.get(
            f"https://api.alquran.cloud/v1/ayah/{surah}:{ayah}/ar.alafasy",
            timeout=20,
        )
        if meta.status_code == 200:
            audio_url = meta.json().get("data", {}).get("audio", "")
            if audio_url:
                audio_resp = requests.get(audio_url, timeout=20)
                if audio_resp.status_code == 200 and len(audio_resp.content) > 2000:
                    out_path.write_bytes(audio_resp.content)
                    return True
    except Exception as exc:
        print(f"[voiceover] AlQuran Cloud fallback failed ({surah}:{ayah}): {str(exc)[:100]}")

    return False


def _fetch_qari_audio(surah: int, start_ayah: int, end_ayah: int, out_path: Path) -> bool:
    """Fetch real Qari recitation for one or more consecutive ayahs and save to out_path."""
    part_paths = []
    try:
        for ayah in range(start_ayah, end_ayah + 1):
            part = config.TEMP_DIR / f"_qari_{surah:03d}_{ayah:03d}.mp3"
            if not _download_ayah_mp3(surah, ayah, part):
                return False
            part_paths.append(part)

        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        cmd = [ffmpeg_exe, "-y"]
        for p in part_paths:
            cmd.extend(["-i", str(p)])
        inputs = "".join(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo[a{i}];" for i in range(len(part_paths)))
        concat_in = "".join(f"[a{i}]" for i in range(len(part_paths)))
        cmd.extend([
            "-filter_complex",
            f"{inputs}{concat_in}concat=n={len(part_paths)}:v=0:a=1[out]",
            "-map", "[out]",
            "-c:a", "libmp3lame",
            "-b:a", "192k",
            str(out_path),
        ])
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"[voiceover] Using Qari audio ({config.QARI_RECITER}) for Quran {surah}:{start_ayah}" + (f"-{end_ayah}" if end_ayah > start_ayah else ""))
        return True
    except Exception as exc:
        print(f"[voiceover] Qari audio assembly failed: {str(exc)[:120]}")
        return False
    finally:
        for p in part_paths:
            p.unlink(missing_ok=True)


def _concat_arabic_and_english(ar_path: Path, en_path: Path, out_path: Path, pause_sec: float = 0.35) -> None:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [
            ffmpeg_exe, "-y",
            "-i", str(ar_path),
            "-i", str(en_path),
            "-filter_complex",
            f"[0:a]aformat=sample_rates=44100:channel_layouts=stereo,apad=pad_dur={pause_sec}[a0];"
            f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo[a1];"
            f"[a0][a1]concat=n=2:v=0:a=1[out]",
            "-map", "[out]",
            "-c:a", "libmp3lame",
            "-b:a", "192k",
            str(out_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def generate_scene_voiceovers(
    scenes: list[dict],
    reference: str = "",
    category: str = "",
) -> list[dict]:
    """Generate MP3 voiceover (Qari/Arabic recitation + English narration) and word timestamps."""
    results = []
    pause_sec = 0.35
    en_voices = [config.TTS_VOICE, "en-US-GuyNeural", "en-GB-RyanNeural"]
    ar_voices = [config.TTS_ARABIC_VOICE, "ar-EG-ShakirNeural"]

    for idx, scene in enumerate(scenes, start=1):
        arabic_text = (scene.get("arabic_recitation") or "").strip()
        arabic_translit = (scene.get("arabic_transliteration") or "").strip()
        display_narration, spoken_narration = _prepare_tts_narration(scene["narration"])
        final_audio = config.TEMP_DIR / f"scene_{idx}.mp3"

        if arabic_text:
            ar_path = config.TEMP_DIR / f"scene_{idx}_ar.mp3"
            en_path = config.TEMP_DIR / f"scene_{idx}_en.mp3"

            quran_parsed = _parse_quran_ref((scene.get("quran_ref") or "").strip())
            if not quran_parsed and reference and (
                scene.get("show_reference_card") or category == "quran_tafsir"
            ) and re.search(r"\b(surah|qur'?an)\b", reference, re.I):
                quran_parsed = _parse_quran_ref(reference)

            if quran_parsed and _fetch_qari_audio(*quran_parsed, ar_path):
                ar_timings = []
            else:
                ar_timings = _synthesize_with_fallback(arabic_text, ar_path, ar_voices, "-5%", "ar")

            raw_en_timings = _synthesize_with_fallback(spoken_narration, en_path, en_voices, config.TTS_RATE, "en")

            ar_dur = get_audio_duration(ar_path)
            en_dur = get_audio_duration(en_path)
            en_timings = _align_word_timings(display_narration, raw_en_timings, en_dur)

            _concat_arabic_and_english(ar_path, en_path, final_audio, pause_sec=pause_sec)
            offset = ar_dur + pause_sec
            shifted_en = [
                {"word": w["word"], "start": w["start"] + offset, "end": w["end"] + offset}
                for w in en_timings
            ]
            total_audio_dur = get_audio_duration(final_audio)

            results.append({
                "scene_number": idx,
                "audio_path": final_audio,
                "duration": max(total_audio_dur + 0.35, 3.0),
                "audio_duration": total_audio_dur,
                "arabic_text": arabic_text,
                "arabic_transliteration": arabic_translit,
                "arabic_duration": ar_dur + 0.20,
                "arabic_word_timings": ar_timings,
                "word_timings": shifted_en,
            })
        else:
            raw_timings = _synthesize_with_fallback(spoken_narration, final_audio, en_voices, config.TTS_RATE, "en")
            duration = get_audio_duration(final_audio)
            word_timings = _align_word_timings(display_narration, raw_timings, duration)

            results.append({
                "scene_number": idx,
                "audio_path": final_audio,
                "duration": max(duration + 0.35, 2.5),
                "audio_duration": duration,
                "arabic_text": "",
                "arabic_transliteration": "",
                "arabic_duration": 0.0,
                "arabic_word_timings": [],
                "word_timings": word_timings,
            })

    return results

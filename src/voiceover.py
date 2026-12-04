import asyncio
import re
import subprocess
import time
from pathlib import Path
import edge_tts
from gtts import gTTS
import imageio_ffmpeg
import config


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


def _concat_arabic_and_english(ar_path: Path, en_path: Path, out_path: Path, pause_sec: float = 0.35) -> None:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [
            ffmpeg_exe, "-y",
            "-i", str(ar_path),
            "-i", str(en_path),
            "-filter_complex",
            f"[0:a]apad=pad_dur={pause_sec}[a0];[a0][1:a]concat=n=2:v=0:a=1[out]",
            "-map", "[out]",
            "-c:a", "libmp3lame",
            "-b:a", "192k",
            str(out_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def generate_scene_voiceovers(scenes: list[dict]) -> list[dict]:
    """Generate MP3 voiceover (Arabic recitation + English narration) and word timestamps."""
    results = []
    pause_sec = 0.35
    en_voices = [config.TTS_VOICE, "en-US-GuyNeural", "en-GB-RyanNeural"]
    ar_voices = [config.TTS_ARABIC_VOICE, "ar-EG-ShakirNeural"]

    for idx, scene in enumerate(scenes, start=1):
        arabic_text = (scene.get("arabic_recitation") or "").strip()
        arabic_translit = (scene.get("arabic_transliteration") or "").strip()
        narration = scene["narration"].strip()
        final_audio = config.TEMP_DIR / f"scene_{idx}.mp3"

        if arabic_text:
            ar_path = config.TEMP_DIR / f"scene_{idx}_ar.mp3"
            en_path = config.TEMP_DIR / f"scene_{idx}_en.mp3"

            ar_timings = _synthesize_with_fallback(arabic_text, ar_path, ar_voices, "-5%", "ar")
            en_timings = _synthesize_with_fallback(narration, en_path, en_voices, config.TTS_RATE, "en")

            ar_dur = get_audio_duration(ar_path)
            en_dur = get_audio_duration(en_path)
            if not en_timings:
                en_timings = _fallback_word_timings(narration, en_dur)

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
            word_timings = _synthesize_with_fallback(narration, final_audio, en_voices, config.TTS_RATE, "en")
            duration = get_audio_duration(final_audio)
            if not word_timings:
                word_timings = _fallback_word_timings(narration, duration)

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

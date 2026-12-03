import asyncio
import re
import subprocess
from pathlib import Path
import edge_tts
import imageio_ffmpeg
import config


def get_audio_duration(audio_path: Path) -> float:
    """Get exact duration of an audio file in seconds using ffmpeg."""
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ffmpeg_exe, "-i", str(audio_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    # ffmpeg prints Duration: HH:MM:SS.ms to stderr
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", proc.stderr)
    if not match:
        return 5.0
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


async def _synthesize_scene(text: str, out_path: Path, voice: str, rate: str) -> list[dict]:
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


def _fallback_word_timings(text: str, duration: float) -> list[dict]:
    words = text.split()
    if not words:
        return []
    step = duration / len(words)
    return [
        {"word": w, "start": i * step, "end": (i + 1) * step}
        for i, w in enumerate(words)
    ]


def generate_scene_voiceovers(scenes: list[dict]) -> list[dict]:
    """Generate MP3 voiceover and word-level timestamps for every scene."""
    results = []
    for idx, scene in enumerate(scenes, start=1):
        narration = scene["narration"].strip()
        audio_path = config.TEMP_DIR / f"scene_{idx}.mp3"
        word_timings = asyncio.run(
            _synthesize_scene(narration, audio_path, config.TTS_VOICE, config.TTS_RATE)
        )
        duration = get_audio_duration(audio_path)
        if not word_timings:
            word_timings = _fallback_word_timings(narration, duration)

        results.append({
            "scene_number": idx,
            "audio_path": audio_path,
            "duration": max(duration + 0.35, 2.5),  # small breathing room after each scene
            "audio_duration": duration,
            "word_timings": word_timings,
        })
    return results

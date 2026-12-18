import subprocess
import wave
from pathlib import Path
import numpy as np
import imageio_ffmpeg
import config


def _format_ass_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hrs}:{mins:02d}:{secs:05.2f}"


def _escape_ass(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def _build_ambient_audio(duration_sec: float, out_wav: Path) -> None:
    """Create a gentle, 100% copyright-free warm harmonic pad in WAV format."""
    sample_rate = 22050
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    # Warm D-minor/fifth harmonic pad (very soft)
    wave_data = (
        0.35 * np.sin(2 * np.pi * 146.83 * t)
        + 0.25 * np.sin(2 * np.pi * 220.00 * t)
        + 0.18 * np.sin(2 * np.pi * 293.66 * t)
        + 0.12 * np.sin(2 * np.pi * 440.00 * t)
    )
    # Slow breathing LFO
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.12 * t)
    wave_data *= lfo

    # Fade in & out
    fade_samples = min(int(sample_rate * 1.5), len(wave_data) // 4)
    if fade_samples > 0:
        wave_data[:fade_samples] *= np.linspace(0, 1, fade_samples)
        wave_data[-fade_samples:] *= np.linspace(1, 0, fade_samples)

    pcm = np.int16(np.clip(wave_data * 0.05, -1.0, 1.0) * 32767)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def _build_ass_subtitles(
    script_data: dict,
    voiceovers: list[dict],
    out_ass: Path,
) -> None:
    """Build ASS subtitle file with top badge, verse card, and word-highlighted captions."""
    category_label = script_data.get("category", "islamic").replace("_", " ").upper()
    reference = script_data.get("reference", "")
    snippet = script_data.get("verse_or_hadith_snippet", "")
    scenes = script_data["scenes"]

    header = f"""[Script Info]
Title: Islamic Reel
ScriptType: v4.00+
PlayResX: {config.VIDEO_WIDTH}
PlayResY: {config.VIDEO_HEIGHT}
WrapStyle: 1

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Badge,DejaVu Sans,34,&H0051C4F5,&H0051C4F5,&H00000000,&H99000000,1,0,0,0,100,100,2,0,3,8,0,8,60,60,110,1
Style: Card,DejaVu Sans,42,&H00FFFFFF,&H00FFFFFF,&H00000000,&HAA101824,1,0,0,0,100,100,0,0,3,16,0,8,90,90,260,1
Style: Arabic,Amiri,62,&H0051C4F5,&H00FFFFFF,&H00000000,&H99000000,1,0,0,0,100,100,0,0,1,5,3,2,70,70,380,1
Style: Translit,DejaVu Sans,42,&H00E8F4FF,&H00FFFFFF,&H00000000,&H99000000,1,1,0,0,100,100,0,0,1,4,2,2,80,80,250,1
Style: Caption,DejaVu Sans,64,&H00FFFFFF,&H0051C4F5,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,5,3,2,80,80,310,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    events = []
    total_dur = sum(v["duration"] for v in voiceovers)

    # Persistent top badge
    badge_text = f"{category_label}  •  {reference}" if reference else category_label
    events.append(
        f"Dialogue: 2,{_format_ass_time(0)},{_format_ass_time(total_dur)},Badge,,0,0,0,,{_escape_ass(badge_text)}"
    )

    cursor = 0.0
    for scene, vo in zip(scenes, voiceovers):
        dur = vo["duration"]
        scene_end = cursor + dur

        # Show reference verse/hadith card if flagged on this scene
        if scene.get("show_reference_card") and snippet:
            card_text = f"“{_escape_ass(snippet)}”\\N— {_escape_ass(reference)}"
            events.append(
                f"Dialogue: 2,{_format_ass_time(cursor + 0.15)},{_format_ass_time(scene_end - 0.15)},Card,,0,0,0,,{card_text}"
            )

        # Show Arabic recitation + Roman transliteration captions while Arabic voice is reciting
        arabic_text = vo.get("arabic_text", "")
        arabic_translit = vo.get("arabic_transliteration", "")
        arabic_dur = vo.get("arabic_duration", 0.0)
        if arabic_text and arabic_dur > 0:
            events.append(
                f"Dialogue: 3,{_format_ass_time(cursor)},{_format_ass_time(cursor + arabic_dur)},Arabic,,0,0,0,,{_escape_ass(arabic_text)}"
            )
            if arabic_translit:
                events.append(
                    f"Dialogue: 3,{_format_ass_time(cursor)},{_format_ass_time(cursor + arabic_dur)},Translit,,0,0,0,,{_escape_ass(arabic_translit)}"
                )

        # Group words into 3-word chunks for punchy Reels/Shorts captions
        timings = vo["word_timings"]
        chunk_size = 3
        for i in range(0, len(timings), chunk_size):
            chunk = timings[i : i + chunk_size]
            c_start = cursor + chunk[0]["start"]
            c_end = cursor + chunk[-1]["end"] + 0.08
            if i + chunk_size < len(timings):
                next_start = cursor + timings[i + chunk_size]["start"]
                c_end = min(c_end, next_start)

            # Build karaoke highlight or active-word highlight
            parts = []
            for w in chunk:
                w_dur_cs = max(10, int((w["end"] - w["start"]) * 100))
                parts.append(f"{{\\kf{w_dur_cs}}}{_escape_ass(w['word'].upper())}")
            line_text = " ".join(parts)
            events.append(
                f"Dialogue: 3,{_format_ass_time(c_start)},{_format_ass_time(c_end)},Caption,,0,0,0,,{line_text}"
            )

        cursor = scene_end

    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")


def _render_scene_clip(
    image_path: Path,
    audio_path: Path,
    duration: float,
    scene_index: int,
    out_mp4: Path,
    ffmpeg_exe: str,
) -> None:
    """Animate a single scene image with Ken Burns motion + dark vignette + scene audio."""
    frames = int(duration * config.VIDEO_FPS)
    w, h = config.VIDEO_WIDTH, config.VIDEO_HEIGHT

    # Alternate subtle zoom-in and zoom-out motions
    if scene_index % 2 == 1:
        zoom_expr = f"min(zoom+0.0012,1.15)"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    else:
        zoom_expr = f"if(lte(zoom,1.0),1.15,max(1.001,zoom-0.0012))"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"

    vf = (
        f"scale=1280:2275:force_original_aspect_ratio=increase,"
        f"crop=1280:2275,"
        f"zoompan=z='{zoom_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s={w}x{h}:fps={config.VIDEO_FPS},"
        f"vignette=PI/4,"
        f"format=yuv420p"
    )

    # Pad audio with silence to match exact scene duration
    cmd = [
        ffmpeg_exe,
        "-y",
        "-loop", "1",
        "-i", str(image_path),
        "-i", str(audio_path),
        "-vf", vf,
        "-af", f"apad=whole_dur={duration:.3f}",
        "-t", f"{duration:.3f}",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "44100",
        "-ac", "2",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def compose_reel(
    script_data: dict,
    voiceovers: list[dict],
    image_paths: list[Path],
    output_path: Path | None = None,
) -> Path:
    """Assemble all animated scenes, captions, and ambient audio into final reel.mp4."""
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    final_path = output_path or (config.OUTPUT_DIR / "reel.mp4")

    scene_clips = []
    for idx, (img_path, vo) in enumerate(zip(image_paths, voiceovers), start=1):
        clip_path = config.TEMP_DIR / f"clip_{idx}.mp4"
        print(f"[video] Rendering animated scene {idx}/{len(voiceovers)}...")
        _render_scene_clip(
            img_path, vo["audio_path"], vo["duration"], idx, clip_path, ffmpeg_exe
        )
        scene_clips.append(clip_path)

    # Concat scene clips
    concat_txt = config.TEMP_DIR / "concat.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in scene_clips), encoding="utf-8"
    )
    raw_concat = config.TEMP_DIR / "raw_concat.mp4"
    subprocess.run(
        [
            ffmpeg_exe, "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(concat_txt),
            "-c", "copy",
            str(raw_concat),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    # Build ASS subtitles & copyright-free ambient pad
    ass_path = config.TEMP_DIR / "captions.ass"
    _build_ass_subtitles(script_data, voiceovers, ass_path)

    total_duration = sum(v["duration"] for v in voiceovers)
    ambient_wav = config.TEMP_DIR / "ambient.wav"
    _build_ambient_audio(total_duration, ambient_wav)

    # Escape path for ffmpeg ass filter (handles Windows backslashes & colons)
    ass_escaped = ass_path.as_posix().replace(":", "\\:")

    print("[video] Burning animated captions and mixing final audio...")
    subprocess.run(
        [
            ffmpeg_exe, "-y",
            "-i", str(raw_concat),
            "-i", str(ambient_wav),
            "-filter_complex",
            f"[0:v]ass='{ass_escaped}'[v];[0:a][1:a]amix=inputs=2:duration=first:dropout_transition=2[a]",
            "-map", "[v]",
            "-map", "[a]",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-movflags", "+faststart",
            str(final_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    print(f"[video] Reel created: {final_path}")
    return final_path

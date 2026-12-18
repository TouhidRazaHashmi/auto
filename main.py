import argparse
import json
import shutil
import config
from src.script_generator import generate_islamic_script, save_history
from src.voiceover import generate_scene_voiceovers
from src.visuals import generate_scene_images
from src.video_maker import compose_reel
from src.upload_youtube import upload_to_youtube
from src.upload_instagram import upload_to_instagram
from src.upload_facebook import upload_to_facebook


def clean_temp_dir() -> None:
    if config.TEMP_DIR.exists():
        shutil.rmtree(config.TEMP_DIR, ignore_errors=True)
    config.TEMP_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Automated Islamic AI Reel & Short Generator")
    parser.add_argument("--dry-run", action="store_true", help="Generate video only, skip uploading")
    parser.add_argument(
        "--category",
        type=str,
        default=None,
        choices=config.CATEGORIES,
        help="Optional category override",
    )
    args = parser.parse_args()

    clean_temp_dir()

    print("[1/5] Generating Islamic script with Gemini...")
    script_data, history, next_idx = generate_islamic_script(category_override=args.category)
    print(f"      Topic: {script_data['topic']} ({script_data['category']})")
    print(f"      Title: {script_data['title']}")

    meta_path = config.OUTPUT_DIR / "metadata.json"
    meta_path.write_text(json.dumps(script_data, indent=2, ensure_ascii=False), encoding="utf-8")

    print("[2/5] Generating neural voiceover & word timestamps (Edge-TTS)...")
    voiceovers = generate_scene_voiceovers(
        script_data["scenes"],
        reference=script_data.get("reference", ""),
        category=script_data.get("category", ""),
        tts_phonetics=script_data.get("tts_phonetics"),
    )

    print("[3/5] Generating cinematic scene visuals...")
    image_paths = generate_scene_images(script_data["scenes"])

    print("[4/5] Composing animated 9:16 Reel with captions...")
    video_path = compose_reel(script_data, voiceovers, image_paths)

    if args.dry_run:
        print("[5/5] Dry run enabled — skipping YouTube & Instagram uploads.")
    else:
        print("[5/5] Uploading to YouTube Shorts, Instagram Reels & Facebook Reels...")
        if config.UPLOAD_TO_YOUTUBE:
            try:
                upload_to_youtube(video_path, script_data)
            except Exception as exc:
                print(f"[youtube] Upload failed: {exc}")

        if config.UPLOAD_TO_INSTAGRAM:
            try:
                upload_to_instagram(video_path, script_data)
            except Exception as exc:
                print(f"[instagram] Upload failed: {exc}")

        if config.UPLOAD_TO_FACEBOOK:
            try:
                upload_to_facebook(video_path, script_data)
            except Exception as exc:
                print(f"[facebook] Upload failed: {exc}")

    history["last_category_index"] = next_idx
    save_history(history, script_data["topic"], script_data["category"])
    print("Done! history.json updated.")


if __name__ == "__main__":
    main()

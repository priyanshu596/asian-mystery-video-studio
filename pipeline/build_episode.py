"""
One-command Asian Mystery Episode Builder.

Reads episodes/<slug>/episode.json and builds:
  1. Mastered studio narration with word-level timestamps
  2. Layered regional horror soundscape + SFX cues + sidechain-ducked -14 LUFS final mix
  3. SRT subtitle file for YouTube/Reels/TikTok accessibility
  4. Audio-anchored public/episodes/<slug>/timeline.json consumed by Remotion
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from dotenv import load_dotenv

from soundscape_engine import build_soundscape_and_mix
from voice_engine import synthesize_episode_voiceover


FPS = 24


def _format_srt_ts(ms: float) -> str:
    total_ms = max(0, int(round(ms)))
    hrs = total_ms // 3_600_000
    mins = (total_ms % 3_600_000) // 60_000
    secs = (total_ms % 60_000) // 1_000
    rem = total_ms % 1_000
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{rem:03d}"


def _build_caption_chunks(words: list[dict], max_words: int = 4) -> list[dict]:
    """Groups word timings into crisp 3-4 word cinematic documentary subtitle lines."""
    chunks: list[dict] = []
    buf: list[dict] = []
    for w in words:
        buf.append(w)
        ends_clause = w["word"].endswith((".", "!", "?", ",", ";", ":", "—"))
        if len(buf) >= max_words or (ends_clause and len(buf) >= 2):
            chunks.append(
                {
                    "text": " ".join(item["word"] for item in buf),
                    "startMs": buf[0]["startMs"],
                    "endMs": buf[-1]["endMs"],
                    "words": buf,
                }
            )
            buf = []
    if buf:
        chunks.append(
            {
                "text": " ".join(item["word"] for item in buf),
                "startMs": buf[0]["startMs"],
                "endMs": buf[-1]["endMs"],
                "words": buf,
            }
        )
    return chunks


def _write_srt(chunks: list[dict], srt_path: Path) -> None:
    lines: list[str] = []
    for idx, ch in enumerate(chunks, start=1):
        lines.append(str(idx))
        lines.append(f"{_format_srt_ts(ch['startMs'])} --> {_format_srt_ts(ch['endMs'])}")
        lines.append(ch["text"])
        lines.append("")
    srt_path.write_text("\n".join(lines), encoding="utf-8")


def build_episode(episode_json: Path) -> Path:
    load_dotenv()
    episode = json.loads(episode_json.read_text(encoding="utf-8"))
    slug = episode["slug"]
    repo_root = Path(__file__).resolve().parent.parent
    public_ep_dir = repo_root / "public" / "episodes" / slug
    audio_dir = public_ep_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    print(f"[1/3] Synthesizing & mastering narration for '{episode['title']}'...")
    narration_wav, scene_timings, total_duration_ms = synthesize_episode_voiceover(episode, audio_dir)

    print(f"[2/3] Generating regional horror soundscape & -14 LUFS sidechain mix...")
    _, final_mix_mp3 = build_soundscape_and_mix(
        episode=episode,
        narration_wav=narration_wav,
        scene_timings=scene_timings,
        total_duration_ms=total_duration_ms,
        audio_dir=audio_dir,
    )

    viral_mode = bool(episode.get("viralMode", False))
    viral_v2 = bool(episode.get("viralV2", False))
    default_outro = 180 if (viral_mode or viral_v2) else 1800
    outro_ms = float(episode.get("outroHoldMs", default_outro))
    total_video_ms = total_duration_ms + outro_ms
    total_frames = int(math.ceil((total_video_ms / 1000.0) * FPS))
    max_words_per_caption = 2 if viral_v2 else (3 if viral_mode else 4)

    all_chunks: list[dict] = []
    timeline_scenes: list[dict] = []
    for idx, (scene, timing) in enumerate(zip(episode["scenes"], scene_timings)):
        start_frame = int(round((timing["startMs"] / 1000.0) * FPS))
        end_frame = (
            total_frames
            if idx == len(episode["scenes"]) - 1
            else int(round((timing["endMs"] / 1000.0) * FPS))
        )
        duration_frames = max(1, end_frame - start_frame)
        chunks = _build_caption_chunks(timing["words"], max_words=max_words_per_caption)
        all_chunks.extend(chunks)

        img_jpg = repo_root / "public" / f"episodes/{slug}/scenes/{scene['id']}.jpg"
        image_rel = (
            f"episodes/{slug}/scenes/{scene['id']}.jpg"
            if img_jpg.exists()
            else f"episodes/{slug}/scenes/{scene['id']}.png"
        )
        video_rel = f"episodes/{slug}/scenes/{scene['id']}.mp4"
        video_abs = repo_root / "public" / video_rel

        timeline_scenes.append(
            {
                "id": scene["id"],
                "beat": scene.get("beat", ""),
                "narration": scene["narration"],
                "image": image_rel,
                "video": video_rel if video_abs.exists() else None,
                "cameraMotion": scene.get("cameraMotion", "slow_push_in"),
                "atmosphere": scene.get("atmosphere", "fog"),
                "colorGrade": scene.get("colorGrade", "noir"),
                "shockCut": bool(scene.get("shockCut", False)),
                "cctvCam": scene.get("cctvCam"),
                "callout": scene.get("callout"),
                "chyron": scene.get("chyron"),
                "chapterTitle": scene.get("chapterTitle"),
                "startFrame": start_frame,
                "durationInFrames": duration_frames,
                "startMs": timing["startMs"],
                "endMs": timing["endMs"],
                "words": timing["words"],
            }
        )

    srt_path = episode_json.parent / "subtitles.srt"
    _write_srt(all_chunks, srt_path)

    aspect = episode.get("aspectRatio", "9:16")
    width, height = (1080, 1920) if aspect == "9:16" else (1920, 1080)

    timeline = {
        "id": episode["id"],
        "slug": slug,
        "language": episode.get("language", "en"),
        "viralMode": viral_mode or viral_v2,
        "viralV2": viral_v2,
        "hookBanner": episode.get("hookBanner", ""),
        "dreadWords": episode.get("dreadWords", []),
        "title": episode["title"],
        "subtitle": episode.get("subtitle", ""),
        "country": episode.get("country", ""),
        "region": episode.get("region", ""),
        "year": episode.get("year", ""),
        "coordinates": episode.get("coordinates", ""),
        "category": episode.get("category", "unsolved"),
        "closingQuestion": episode.get("closingQuestion", ""),
        "caseStatus": episode.get("caseStatus", "UNSOLVED"),
        "accentColor": episode.get("accentColor", "#c83e2b"),
        "fps": FPS,
        "width": width,
        "height": height,
        "durationInFrames": total_frames,
        "durationSeconds": round(total_frames / FPS, 2),
        "audioTrack": f"episodes/{slug}/audio/{final_mix_mp3.name}",
        "captions": all_chunks,
        "scenes": timeline_scenes,
    }

    timeline_path = public_ep_dir / "timeline.json"
    timeline_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")

    # Also copy timeline snapshot alongside episode.json for version-controlled inspection
    (episode_json.parent / "timeline.json").write_text(
        json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"[3/3] Built timeline ({timeline['durationSeconds']}s, {total_frames} frames, {len(all_chunks)} caption lines)")
    print(f"      Audio mix: {final_mix_mp3}")
    print(f"      Timeline : {timeline_path}")
    print(f"      Subtitles: {srt_path}")
    return timeline_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build audio, soundscape, captions, and timeline for an episode.")
    parser.add_argument("episode_json", type=Path, help="Path to episodes/<slug>/episode.json")
    args = parser.parse_args()
    build_episode(args.episode_json.resolve())


if __name__ == "__main__":
    main()

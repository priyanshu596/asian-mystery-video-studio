"""
Upgrade rendered episodes with studio-grade FluidSynth cinematic horror BGM
without re-rendering video frames (lossless H.264 stream copy + fresh -14 LUFS AAC audio).

Usage:
  .venv/bin/python scripts/upgrade_bgm_all.py                     # upgrades episodes 03..10
  .venv/bin/python scripts/upgrade_bgm_all.py 09-v2-hi-shaniwar-wada
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

from soundscape_engine import build_soundscape_and_mix  # noqa: E402
from qc_video import measure_loudness  # noqa: E402

DEFAULT_EPISODES = [
    "03-en-kuldhara-curse",
    "04-en-lop-nur-peng-jiamu",
    "05-en-inunaki-tunnel",
    "06-hi-bhangarh-fort",
    "07-hi-jatinga-valley",
    "08-hi-fengmen-village",
    "09-v2-hi-shaniwar-wada",
    "10-v2-en-beijing-ghost-subway",
]


def _rms_db(wav_path: Path) -> float:
    data, _ = sf.read(wav_path, dtype="float32")
    rms = float(np.sqrt(np.mean(data ** 2) + 1e-12))
    return 20.0 * float(np.log10(rms))


def upgrade_episode(ep_id: str) -> dict:
    ep_dir = ROOT / "episodes" / ep_id
    pub_audio = ROOT / "public" / "episodes" / ep_id / "audio"
    ep_json = ep_dir / "episode.json"
    tl_json = ep_dir / "timeline.json"
    narr_wav = pub_audio / "narration_master.wav"
    mp4_path = ep_dir / "output.mp4"

    episode = json.loads(ep_json.read_text(encoding="utf-8"))
    timeline = json.loads(tl_json.read_text(encoding="utf-8"))
    fps = float(timeline["fps"])
    total_ms = (float(timeline["durationInFrames"]) / fps) * 1000.0
    scene_timings = [
        {
            "id": s["id"],
            "startMs": (s["startFrame"] / fps) * 1000.0,
            "endMs": ((s["startFrame"] + s["durationInFrames"]) / fps) * 1000.0,
        }
        for s in timeline["scenes"]
    ]

    _, final_mix_mp3 = build_soundscape_and_mix(
        episode=episode,
        narration_wav=narr_wav,
        scene_timings=scene_timings,
        total_duration_ms=total_ms,
        audio_dir=pub_audio,
    )

    bgm_db = _rms_db(pub_audio / "bgm.wav")
    narr_db = _rms_db(narr_wav)

    if mp4_path.exists():
        tmp_mp4 = mp4_path.with_suffix(".bgm.mp4")
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(mp4_path),
            "-i", str(final_mix_mp3),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "48000",
            "-shortest",
            "-movflags", "+faststart",
            str(tmp_mp4),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Remux failed for {ep_id}: {res.stderr.strip()}")
        tmp_mp4.replace(mp4_path)
        loud = measure_loudness(mp4_path)
    else:
        loud = {"integratedLUFS": None, "truePeakDBTP": None}

    return {
        "episode": ep_id,
        "theme": episode.get("audio", {}).get("theme"),
        "bgmRmsDb": round(bgm_db, 2),
        "narrationRmsDb": round(narr_db, 2),
        "integratedLUFS": loud.get("input_i"),
        "truePeakDBTP": loud.get("input_tp"),
    }


def main() -> None:
    targets = sys.argv[1:] if len(sys.argv) > 1 else DEFAULT_EPISODES
    results = []
    for ep_id in targets:
        print(f"=== Upgrading BGM for {ep_id} ===", flush=True)
        info = upgrade_episode(ep_id)
        print(json.dumps(info), flush=True)
        results.append(info)
    print(f"\nUpgraded {len(results)} episodes with cinematic horror BGM.", flush=True)


if __name__ == "__main__":
    main()

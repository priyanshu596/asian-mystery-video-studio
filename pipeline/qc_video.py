"""
Automated Video & Audio Quality Control (QA) + Contact Sheet Generator.

Checks:
  - Stream metadata (codec, pixel format, resolution, fps, duration, bitrate)
  - Audio EBU R128 loudness (LUFS integrated, true peak dBTP)
  - Accidental pure-black frame detection
  - Renders a crisp 3x3 timestamped contact sheet JPEG for visual inspection
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def probe_video(video_path: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_format", "-show_streams",
        "-of", "json",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def measure_loudness(video_path: Path) -> dict:
    cmd = [
        "ffmpeg", "-hide_banner", "-i", str(video_path),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, re.DOTALL)
    if not m:
        return {}
    return json.loads(m.group(0))


def detect_black_frames(video_path: Path) -> list[str]:
    cmd = [
        "ffmpeg", "-hide_banner", "-i", str(video_path),
        "-vf", "blackdetect=d=0.6:pix_th=0.04",
        "-an", "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return [line.strip() for line in res.stderr.splitlines() if "black_start:" in line]


def generate_contact_sheet(video_path: Path, duration_s: float, out_path: Path) -> Path:
    cols, rows = 3, 3
    count = cols * rows
    timestamps = [duration_s * (i + 0.5) / count for i in range(count)]
    tmp_dir = out_path.parent / ".qc_frames"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    tiles: list[Image.Image] = []
    for idx, ts in enumerate(timestamps):
        frame_path = tmp_dir / f"f_{idx:02d}.jpg"
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{ts:.2f}", "-i", str(video_path),
                "-frames:v", "1", "-q:v", "2", str(frame_path),
            ],
            check=True,
        )
        img = Image.open(frame_path).convert("RGB")
        # Resize preserving aspect ratio to max 360px wide
        target_w = 360
        target_h = int(img.height * (target_w / img.width))
        img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        draw = ImageDraw.Draw(img)
        draw.rectangle([(6, 6), (92, 30)], fill=(0, 0, 0))
        draw.text((12, 11), f"{ts:05.2f}s", fill=(255, 240, 210))
        tiles.append(img)

    tw, th = tiles[0].size
    pad = 10
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (14, 14, 16))
    for idx, tile in enumerate(tiles):
        r, c = divmod(idx, cols)
        sheet.paste(tile, (pad + c * (tw + pad), pad + r * (th + pad)))

    sheet.save(out_path, quality=92)
    for f in tmp_dir.glob("*.jpg"):
        f.unlink()
    tmp_dir.rmdir()
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Run QA checks and build a 3x3 contact sheet for a rendered video.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--contact-sheet", type=Path, default=None)
    args = parser.parse_args()

    info = probe_video(args.video)
    v_stream = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    a_stream = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
    dur = float(info["format"]["duration"])
    size_mb = float(info["format"]["size"]) / (1024 * 1024)
    loudness = measure_loudness(args.video)
    blacks = detect_black_frames(args.video)

    sheet_path = args.contact_sheet or args.video.with_name("contact_sheet.jpg")
    generate_contact_sheet(args.video, dur, sheet_path)

    report = {
        "file": str(args.video),
        "sizeMB": round(size_mb, 2),
        "durationSeconds": round(dur, 2),
        "video": {
            "codec": v_stream.get("codec_name"),
            "pix_fmt": v_stream.get("pix_fmt"),
            "width": v_stream.get("width"),
            "height": v_stream.get("height"),
            "fps": v_stream.get("r_frame_rate"),
        },
        "audio": {
            "codec": a_stream.get("codec_name"),
            "sampleRate": a_stream.get("sample_rate"),
            "channels": a_stream.get("channels"),
            "integratedLUFS": loudness.get("input_i"),
            "truePeakDBTP": loudness.get("input_tp"),
        },
        "blackSegments": blacks,
        "contactSheet": str(sheet_path),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

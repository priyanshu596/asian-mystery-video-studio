#!/usr/bin/env python3
"""
Fast batch renderer + lossless faststart + broadcast QA for viral Shorts.

Usage:
  .venv/bin/python scripts/render_batch.py english
  .venv/bin/python scripts/render_batch.py hindi
  .venv/bin/python scripts/render_batch.py all
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
PY = str(REPO_ROOT / ".venv" / "bin" / "python")

GROUPS = {
    "english": [
        ("KuldharaCurseEN", "03-en-kuldhara-curse"),
        ("LopNurPengJiamuEN", "04-en-lop-nur-peng-jiamu"),
        ("InunakiTunnelEN", "05-en-inunaki-tunnel"),
    ],
    "hindi": [
        ("BhangarhFortHI", "06-hi-bhangarh-fort"),
        ("JatingaValleyHI", "07-hi-jatinga-valley"),
        ("FengmenVillageHI", "08-hi-fengmen-village"),
    ],
}
GROUPS["all"] = GROUPS["english"] + GROUPS["hindi"]


def render_one(comp_id: str, slug: str) -> None:
    t0 = time.time()
    out_mp4 = REPO_ROOT / "episodes" / slug / "output.mp4"
    tmp_mp4 = REPO_ROOT / "episodes" / slug / "output_fast.mp4"
    sheet_jpg = REPO_ROOT / "episodes" / slug / "contact_sheet.jpg"

    print(f"\n=== Rendering {comp_id} -> episodes/{slug}/output.mp4 ===", flush=True)
    subprocess.run(
        [
            "npx",
            "remotion",
            "render",
            "src/index.ts",
            comp_id,
            str(out_mp4),
            "--codec=h264",
            "--crf=22",
            "--x264-preset=veryfast",
            "--pixel-format=yuv420p",
            "--jpeg-quality=85",
            "--concurrency=4",
            "--log=error",
        ],
        cwd=str(REPO_ROOT),
        check=True,
    )

    # Instant lossless faststart remux (0.2s)
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(out_mp4), "-c", "copy", "-movflags", "+faststart", str(tmp_mp4),
        ],
        check=True,
    )
    tmp_mp4.replace(out_mp4)

    # Automated QA + 3x3 contact sheet
    subprocess.run(
        [PY, str(REPO_ROOT / "pipeline" / "qc_video.py"), str(out_mp4), "--contact-sheet", str(sheet_jpg)],
        cwd=str(REPO_ROOT),
        check=True,
    )
    print(f"=== Done {comp_id} in {time.time() - t0:.1f}s ===", flush=True)


def main() -> None:
    group = sys.argv[1] if len(sys.argv) > 1 else "all"
    if group not in GROUPS:
        raise SystemExit(f"Unknown group '{group}'. Use: english, hindi, all")
    for comp_id, slug in GROUPS[group]:
        render_one(comp_id, slug)


if __name__ == "__main__":
    main()

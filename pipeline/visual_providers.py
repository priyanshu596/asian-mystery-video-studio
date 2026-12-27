"""
Pluggable AI Visual & Motion Provider Adapter.

Supports:
  - local (default): uses pre-generated 35mm cinema keyframes in public/episodes/<slug>/scenes/
  - fal: generates photorealistic stills via FLUX.2 Pro or animates keyframes via Kling 2.1 / Wan 2.2
  - gemini: generates photorealistic stills via Imagen 3 / Veo when GEMINI_API_KEY is configured
"""

from __future__ import annotations

import argparse
import base64
import json
import os
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv


def generate_image_fal(prompt: str, aspect_ratio: str, out_path: Path) -> None:
    fal_key = os.getenv("FAL_KEY", "").strip()
    if not fal_key:
        raise RuntimeError("FAL_KEY not set. Export FAL_KEY or add it to .env.")
    size = "portrait_16_9" if aspect_ratio == "9:16" else "landscape_16_9"
    resp = requests.post(
        "https://fal.run/fal-ai/flux-pro/v1.1",
        headers={"Authorization": f"Key {fal_key}", "Content-Type": "application/json"},
        json={"prompt": prompt, "image_size": size, "safety_tolerance": "5"},
        timeout=120,
    )
    resp.raise_for_status()
    img_url = resp.json()["images"][0]["url"]
    img_bytes = requests.get(img_url, timeout=60).content
    out_path.write_bytes(img_bytes)


def generate_image_gemini(prompt: str, aspect_ratio: str, out_path: Path) -> None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set. Export GEMINI_API_KEY or add it to .env.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/imagen-3.0-generate-002:predict?key={api_key}"
    resp = requests.post(
        url,
        headers={"Content-Type": "application/json"},
        json={
            "instances": [{"prompt": prompt}],
            "parameters": {"sampleCount": 1, "aspectRatio": aspect_ratio},
        },
        timeout=120,
    )
    resp.raise_for_status()
    b64 = resp.json()["predictions"][0]["bytesBase64Encoded"]
    out_path.write_bytes(base64.b64decode(b64))


def ensure_episode_visuals(episode_path: Path, provider: str = "local", overwrite: bool = False) -> list[Path]:
    load_dotenv()
    episode = json.loads(episode_path.read_text(encoding="utf-8"))
    slug = episode["slug"]
    aspect_ratio = episode.get("aspectRatio", "9:16")
    anchor = episode.get("continuityAnchor", "")
    repo_root = Path(__file__).resolve().parent.parent
    scenes_dir = repo_root / "public" / "episodes" / slug / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    outputs: list[Path] = []
    for scene in episode["scenes"]:
        out_path = scenes_dir / f"{scene['id']}.png"
        full_prompt = f"{scene['imagePrompt']} {anchor}".strip()
        if out_path.exists() and not overwrite:
            outputs.append(out_path)
            continue
        if provider == "fal":
            print(f"[fal] Generating {out_path.name}...")
            generate_image_fal(full_prompt, aspect_ratio, out_path)
        elif provider == "gemini":
            print(f"[gemini] Generating {out_path.name}...")
            generate_image_gemini(full_prompt, aspect_ratio, out_path)
        else:
            print(f"[local] Missing scene image: {out_path} (generate with agent image tool or use --provider fal|gemini)")
        outputs.append(out_path)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate photorealistic scene visuals for an episode.")
    parser.add_argument("episode_json", type=Path, help="Path to episodes/<slug>/episode.json")
    parser.add_argument("--provider", choices=["local", "fal", "gemini"], default="local")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    ensure_episode_visuals(args.episode_json, provider=args.provider, overwrite=args.overwrite)


if __name__ == "__main__":
    main()

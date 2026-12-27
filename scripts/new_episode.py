#!/usr/bin/env python3
"""
Scaffold a new Asian Mystery episode directory from stories/catalog.json or a custom slug.

Usage:
  .venv/bin/python scripts/new_episode.py --from-catalog 03-lop-nur-peng-jiamu
  .venv/bin/python scripts/new_episode.py --slug 11-shaniwar-wada --title "The Cries of Shaniwar Wada" --country India --region "Pune, Maharashtra" --year 1773
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent


def scaffold_episode(meta: dict) -> Path:
    slug = meta["slug"]
    ep_dir = REPO_ROOT / "episodes" / slug
    pub_dir = REPO_ROOT / "public" / "episodes" / slug / "scenes"
    ep_dir.mkdir(parents=True, exist_ok=True)
    pub_dir.mkdir(parents=True, exist_ok=True)

    episode = {
        "id": slug,
        "slug": slug,
        "title": meta["title"],
        "subtitle": meta.get("subtitle", f"An Unsolved Mystery from {meta['country']}"),
        "country": meta["country"],
        "region": meta["region"],
        "year": str(meta["year"]),
        "coordinates": meta.get("coordinates", ""),
        "category": meta.get("category", "unsolved"),
        "caseStatus": "UNSOLVED",
        "closingQuestion": meta.get("closingQuestion", "What really happened—and why has no answer survived?"),
        "accentColor": "#C83E2B" if meta["country"] == "China" else "#5D92B1",
        "aspectRatio": "9:16",
        "outroHoldMs": 2200,
        "continuityAnchor": (
            f"{meta['region']} archival documentary cinema still, 35mm Kodak film grain, "
            "muted desaturated natural palette, practical lighting only, A24 photojournalism realism, no text, no watermarks."
        ),
        "voice": {
            "provider": "edge",
            "voice": "en-US-AndrewMultilingualNeural" if meta["country"] == "China" else "en-GB-RyanNeural",
            "rate": "-7%",
            "pitch": "-3Hz",
        },
        "audio": {"theme": meta.get("theme", "urban_noir_china")},
        "scenes": [
            {
                "id": "scene_01",
                "beat": "cold_open",
                "chyron": f"{meta['year']} // {meta['region'].upper()}",
                "narration": meta.get("hook", "Write your 5-beat documentary cold open here."),
                "imagePrompt": f"Wide 35mm anamorphic establishing documentary shot of {meta['region']} at dusk, atmospheric mist.",
                "cameraMotion": "slow_push_in",
                "atmosphere": "fog",
                "colorGrade": "noir",
                "sfxCue": "sub_hit",
                "leadSilenceMs": 550,
                "tailSilenceMs": 520,
            }
        ],
    }

    ep_json = ep_dir / "episode.json"
    ep_json.write_text(json.dumps(episode, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Created episode scaffold: {ep_json}")
    print(f"Place scene visuals in:   {pub_dir}")
    print(f"Next step:                .venv/bin/python pipeline/build_episode.py {ep_json.relative_to(REPO_ROOT)}")
    return ep_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a new Asian Mystery episode.")
    parser.add_argument("--from-catalog", help="Story slug from stories/catalog.json")
    parser.add_argument("--slug")
    parser.add_argument("--title")
    parser.add_argument("--country", default="Asia")
    parser.add_argument("--region", default="Unknown Region")
    parser.add_argument("--year", default="Unknown")
    args = parser.parse_args()

    if args.from_catalog:
        catalog = json.loads((REPO_ROOT / "stories" / "catalog.json").read_text(encoding="utf-8"))
        match = next((s for s in catalog["stories"] if s["slug"] == args.from_catalog), None)
        if not match:
            raise SystemExit(f"Slug '{args.from_catalog}' not found in stories/catalog.json")
        scaffold_episode(match)
    elif args.slug and args.title:
        scaffold_episode(
            {
                "slug": args.slug,
                "title": args.title,
                "country": args.country,
                "region": args.region,
                "year": args.year,
            }
        )
    else:
        raise SystemExit("Provide either --from-catalog <slug> or --slug and --title.")


if __name__ == "__main__":
    main()

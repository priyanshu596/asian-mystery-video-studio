#!/usr/bin/env python3
"""
Zero-Subscription Direct Dual Publisher ($0/month, 5-10+ uploads/day).

Publishes directly to:
  1. YouTube Shorts via Google's official YouTube Data API v3 (pipeline/youtube_upload.py)
     - 10,000 free quota units/day = 6 uploads/day free per Google Cloud project
     - 12+ uploads/day free with 2 projects, or 30-60/day free via Google's free quota extension
     - Automatically reads social.json viral titles/descriptions/tags + posts first comment
  2. Instagram Reels via Meta's official Instagram Graph API (pipeline/instagram_upload.py)
     - 50+ Reels/day completely free for your own Creator/Business account (no App Review needed)
     - Uses your public GitHub raw/release MP4 URL (zero paid video hosting)

Usage:
  .venv/bin/python pipeline/publish_free.py --all --dry-run
  .venv/bin/python pipeline/publish_free.py --all --platforms youtube,instagram --privacy public
  .venv/bin/python pipeline/publish_free.py episodes/02-roopkund-skeleton-lake --platforms youtube --privacy public
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from instagram_upload import publish_reel, resolve_media_urls
from youtube_upload import (
    get_access_token as get_yt_token,
    load_episode_publish_payload,
    post_first_comment as post_yt_first_comment,
    upload_video_resumable,
    verify_channel,
)


REPO_ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    load_dotenv(REPO_ROOT / ".env")
    parser = argparse.ArgumentParser(description="Direct $0/month publisher for YouTube Shorts & Instagram Reels.")
    parser.add_argument("episode_dirs", nargs="*", type=Path)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--platforms", default="youtube,instagram")
    parser.add_argument("--privacy", choices=["public", "unlisted", "private"], default="public")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    platforms = [p.strip().lower() for p in args.platforms.split(",") if p.strip()]
    targets = (
        sorted(p.parent for p in (REPO_ROOT / "episodes").glob("*/output.mp4"))
        if args.all
        else [p.resolve() for p in args.episode_dirs]
    )
    if not targets:
        parser.print_help()
        sys.exit(1)

    if args.dry_run:
        out = []
        for ep_dir in targets:
            row = {"episode": ep_dir.name, "platforms": platforms}
            if "youtube" in platforms:
                vp, payload = load_episode_publish_payload(ep_dir, privacy_override=args.privacy)
                row["youtube"] = {
                    "title": payload["snippet"]["title"],
                    "privacy": payload["status"]["privacyStatus"],
                    "sizeMB": round(vp.stat().st_size / (1024 * 1024), 2),
                }
            if "instagram" in platforms:
                v_url, c_url = resolve_media_urls(ep_dir)
                row["instagram"] = {"videoUrl": v_url, "coverUrl": c_url}
            out.append(row)
        print(json.dumps({"dryRun": True, "mode": "direct_zero_subscription", "episodes": out}, indent=2))
        return

    yt_token = get_yt_token() if "youtube" in platforms else None
    if yt_token:
        ch = verify_channel(yt_token)
        if ch.get("verified"):
            print(f"YouTube Direct API ready: {ch['title']} ({ch.get('customUrl') or ch['channelId']})")

    ig_user_id = os.getenv("INSTAGRAM_USER_ID", "").strip()
    ig_token = os.getenv("INSTAGRAM_ACCESS_TOKEN", "").strip()
    if "instagram" in platforms and (not ig_user_id or not ig_token):
        raise RuntimeError("Missing INSTAGRAM_USER_ID or INSTAGRAM_ACCESS_TOKEN for direct Instagram Reels publishing.")

    results = {}
    for ep_dir in targets:
        ep_res = {}
        if "youtube" in platforms and yt_token:
            vp, payload = load_episode_publish_payload(ep_dir, privacy_override=args.privacy)
            print(f"[YouTube Direct] Uploading {ep_dir.name}: {payload['snippet']['title']}...")
            yt_res = upload_video_resumable(vp, payload, yt_token)
            social_path = ep_dir / "social.json"
            if social_path.exists():
                fc = json.loads(social_path.read_text(encoding="utf-8")).get("youtubeFirstComment", "").strip()
                if fc:
                    yt_res["firstCommentId"] = post_yt_first_comment(yt_res["videoId"], fc, yt_token)
            ep_res["youtube"] = yt_res
        if "instagram" in platforms:
            print(f"[Instagram Direct] Publishing {ep_dir.name} Reel...")
            ep_res["instagram"] = publish_reel(ep_dir, ig_user_id, ig_token)
        results[ep_dir.name] = ep_res

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

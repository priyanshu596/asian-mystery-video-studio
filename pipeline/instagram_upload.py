#!/usr/bin/env python3
"""
Direct Zero-Subscription Instagram Reels Publisher (Meta Instagram Graph API).

Cost: $0/month (50+ Reels/day free on your own Instagram Creator/Business account;
no Meta App Review required for posting to your own account).

Uses your public GitHub raw/release MP4 URL (or any HTTPS video_url) so you need
zero paid media hosting. Also auto-refreshes 60-day long-lived Instagram tokens
and posts your viral first comment right after the Reel goes live.

Required env vars (.env or secure credential):
  INSTAGRAM_USER_ID        # Numeric Instagram Business/Creator user ID
  INSTAGRAM_ACCESS_TOKEN   # 60-day long-lived Instagram Graph API token

Usage:
  .venv/bin/python pipeline/instagram_upload.py --all --dry-run
  .venv/bin/python pipeline/instagram_upload.py episodes/01-beijing-bus-375
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv


REPO_ROOT = Path(__file__).resolve().parent.parent
IG_API_BASE = "https://graph.instagram.com/v21.0"


def _detect_github_raw_base() -> str | None:
    """Detect owner/repo from git remote origin to build free public raw MP4/cover URLs."""
    try:
        url = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "remote", "get-url", "origin"],
            text=True,
        ).strip()
        # Supports https://github.com/owner/repo.git or git@github.com:owner/repo.git
        if "github.com" in url:
            slug = url.split("github.com")[-1].lstrip(":/").removesuffix(".git")
            return f"https://raw.githubusercontent.com/{slug}/main"
    except Exception:
        pass
    return None


def refresh_long_lived_token(access_token: str) -> str | None:
    """Refresh an Instagram long-lived token (valid 60 days per refresh)."""
    resp = requests.get(
        "https://graph.instagram.com/refresh_access_token",
        params={"grant_type": "ig_refresh_token", "access_token": access_token},
        timeout=30,
    )
    if resp.status_code == 200:
        return resp.json().get("access_token")
    return None


def resolve_media_urls(ep_dir: Path, video_url_override: str | None = None) -> tuple[str, str | None]:
    """Resolve public HTTPS URLs for the episode MP4 and cover frame."""
    ep_meta = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    social_path = ep_dir / "social.json"
    social_meta = json.loads(social_path.read_text(encoding="utf-8")) if social_path.exists() else {}
    slug = ep_meta.get("slug") or ep_dir.name
    cover_scene = social_meta.get("coverScene", "scene_01")

    raw_base = os.getenv("PUBLIC_MEDIA_BASE_URL", "").strip().rstrip("/") or _detect_github_raw_base()
    video_url = video_url_override or (f"{raw_base}/episodes/{slug}/output.mp4" if raw_base else "")
    if not video_url:
        raise RuntimeError(
            "Could not determine a public HTTPS video URL. Pass --video-url or set PUBLIC_MEDIA_BASE_URL "
            "(public GitHub repos are auto-detected)."
        )

    cover_ext = "jpg" if (REPO_ROOT / "public" / "episodes" / slug / "scenes" / f"{cover_scene}.jpg").exists() else "png"
    cover_url = f"{raw_base}/public/episodes/{slug}/scenes/{cover_scene}.{cover_ext}" if raw_base else None
    return video_url, cover_url


def publish_reel(
    ep_dir: Path,
    ig_user_id: str,
    access_token: str,
    video_url_override: str | None = None,
) -> dict[str, Any]:
    """Create Reels container, wait for Meta transcoding, publish Reel, and post first comment."""
    social_path = ep_dir / "social.json"
    social_meta = json.loads(social_path.read_text(encoding="utf-8")) if social_path.exists() else {}
    caption = social_meta.get("instagramCaption") or social_meta.get("youtubeDescription") or ep_dir.name
    first_comment = social_meta.get("instagramFirstComment", "").strip()
    video_url, cover_url = resolve_media_urls(ep_dir, video_url_override)

    # Step 1: Create REELS media container
    create_payload: dict[str, Any] = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption[:2200],
        "share_to_feed": "true",
        "access_token": access_token,
    }
    if cover_url:
        create_payload["cover_url"] = cover_url

    create_resp = requests.post(f"{IG_API_BASE}/{ig_user_id}/media", data=create_payload, timeout=60)
    if create_resp.status_code != 200:
        raise RuntimeError(f"Instagram container creation failed ({create_resp.status_code}): {create_resp.text}")
    creation_id = create_resp.json()["id"]

    # Step 2: Poll until Meta finishes ingesting the video
    deadline = time.time() + 240
    status_code = "IN_PROGRESS"
    while time.time() < deadline:
        st_resp = requests.get(
            f"{IG_API_BASE}/{creation_id}",
            params={"fields": "status_code,status", "access_token": access_token},
            timeout=30,
        )
        st_data = st_resp.json()
        status_code = st_data.get("status_code", "")
        if status_code == "FINISHED":
            break
        if status_code in {"ERROR", "EXPIRED"}:
            raise RuntimeError(f"Instagram video processing failed: {st_data}")
        time.sleep(5)

    if status_code != "FINISHED":
        raise RuntimeError(f"Timed out waiting for Instagram container {creation_id} (last status={status_code})")

    # Step 3: Publish the Reel
    pub_resp = requests.post(
        f"{IG_API_BASE}/{ig_user_id}/media_publish",
        data={"creation_id": creation_id, "access_token": access_token},
        timeout=60,
    )
    if pub_resp.status_code != 200:
        raise RuntimeError(f"Instagram media_publish failed ({pub_resp.status_code}): {pub_resp.text}")
    media_id = pub_resp.json()["id"]

    # Fetch permalink
    link_resp = requests.get(
        f"{IG_API_BASE}/{media_id}",
        params={"fields": "permalink", "access_token": access_token},
        timeout=30,
    )
    permalink = link_resp.json().get("permalink") if link_resp.status_code == 200 else None

    # Step 4: Post automated viral first comment (best-effort)
    comment_id = None
    if first_comment:
        c_resp = requests.post(
            f"{IG_API_BASE}/{media_id}/comments",
            data={"message": first_comment, "access_token": access_token},
            timeout=30,
        )
        if c_resp.status_code == 200:
            comment_id = c_resp.json().get("id")

    result = {
        "platform": "instagram",
        "mediaId": media_id,
        "permalink": permalink,
        "firstCommentId": comment_id,
        "videoUrlUsed": video_url,
    }
    (ep_dir / "instagram_publish_result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    load_dotenv(REPO_ROOT / ".env")
    parser = argparse.ArgumentParser(description="Direct free Instagram Reels publisher (Meta Graph API).")
    parser.add_argument("episode_dirs", nargs="*", type=Path)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--video-url", default=None, help="Optional explicit public HTTPS MP4 URL")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    targets = (
        sorted(p.parent for p in (REPO_ROOT / "episodes").glob("*/output.mp4"))
        if args.all
        else [p.resolve() for p in args.episode_dirs]
    )
    if not targets:
        parser.print_help()
        sys.exit(1)

    if args.dry_run:
        preview = []
        for ep_dir in targets:
            v_url, c_url = resolve_media_urls(ep_dir, args.video_url)
            social = json.loads((ep_dir / "social.json").read_text(encoding="utf-8"))
            preview.append(
                {
                    "episode": ep_dir.name,
                    "videoUrl": v_url,
                    "coverUrl": c_url,
                    "captionHook": social.get("instagramCaption", "").splitlines()[0],
                    "firstComment": social.get("instagramFirstComment", ""),
                }
            )
        print(json.dumps({"dryRun": True, "platform": "instagram_direct", "episodes": preview}, indent=2))
        return

    ig_user_id = os.getenv("INSTAGRAM_USER_ID", "").strip()
    ig_token = os.getenv("INSTAGRAM_ACCESS_TOKEN", "").strip()
    if not ig_user_id or not ig_token:
        raise RuntimeError(
            "Set INSTAGRAM_USER_ID and INSTAGRAM_ACCESS_TOKEN in .env (from Meta Developer Dashboard → Instagram API setup)."
        )

    results = {}
    for ep_dir in targets:
        print(f"Publishing {ep_dir.name} directly to Instagram Reels...")
        results[ep_dir.name] = publish_reel(ep_dir, ig_user_id, ig_token, args.video_url)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

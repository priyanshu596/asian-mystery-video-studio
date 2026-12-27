#!/usr/bin/env python3
"""
Unified One-Key Publisher for YouTube Shorts + Instagram Reels (and TikTok/X/Threads).

Uses Upload-Post (https://api.upload-post.com) so you connect your YouTube channel and
Instagram account once in your browser, paste ONE API key (UPLOAD_POST_API_KEY), and
publish any rendered episode simultaneously to both YouTube Shorts and Instagram Reels.

Usage:
  .venv/bin/python pipeline/publish_social.py --all --dry-run
  .venv/bin/python pipeline/publish_social.py --all --platforms youtube,instagram --privacy unlisted
  .venv/bin/python pipeline/publish_social.py episodes/01-beijing-bus-375 --privacy public
  .venv/bin/python pipeline/publish_social.py --check-profile
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv


REPO_ROOT = Path(__file__).resolve().parent.parent
API_BASE = "https://api.upload-post.com/api"


def _auth_headers(api_key: str, extra: dict[str, str] | None = None) -> dict[str, str]:
    headers = {"Authorization": f"Apikey {api_key}"}
    if extra:
        headers.update(extra)
    return headers


def get_api_key() -> str:
    load_dotenv(REPO_ROOT / ".env")
    key = os.getenv("UPLOAD_POST_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "UPLOAD_POST_API_KEY is not set. Save it in the secure credential prompt or in .env."
        )
    return key


def discover_profile(api_key: str, preferred_user: str | None = None) -> tuple[str, list[str]]:
    """Auto-discover the connected Upload-Post profile username and its linked platforms."""
    resp = requests.get(
        f"{API_BASE}/uploadposts/users",
        headers=_auth_headers(api_key),
        timeout=30,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Failed to fetch Upload-Post profiles ({resp.status_code}): {resp.text}")

    data = resp.json()
    profiles = data.get("profiles") or data.get("users") or (data if isinstance(data, list) else [])
    if not profiles:
        raise RuntimeError(
            "No Upload-Post profile found yet. Open https://app.upload-post.com/manage-users, "
            "create a profile, and connect your YouTube and Instagram accounts."
        )

    chosen = None
    if preferred_user:
        for p in profiles:
            if p.get("username") == preferred_user or p.get("user") == preferred_user:
                chosen = p
                break
        if not chosen:
            names = [p.get("username") or p.get("user") for p in profiles]
            raise RuntimeError(f"Profile '{preferred_user}' not found. Available profiles: {names}")
    else:
        # Prefer a profile that has youtube or instagram connected
        for p in profiles:
            socials = p.get("social_accounts") or {}
            connected = [k for k, v in socials.items() if v]
            if "youtube" in connected or "instagram" in connected:
                chosen = p
                break
        chosen = chosen or profiles[0]

    username = chosen.get("username") or chosen.get("user")
    socials = chosen.get("social_accounts") or {}
    connected = [k for k, v in socials.items() if v]
    return str(username), connected


def load_social_payload(
    ep_dir: Path,
    platforms: list[str],
    privacy_override: str | None = None,
) -> tuple[Path, Path | None, Path | None, dict[str, Any]]:
    """Load video, optional SRT subtitles, optional cover image, and multi-platform metadata."""
    video_path = ep_dir / "output.mp4"
    if not video_path.exists():
        raise FileNotFoundError(f"Rendered video not found: {video_path}")

    social_path = ep_dir / "social.json"
    yt_path = ep_dir / "youtube.json"
    ep_path = ep_dir / "episode.json"

    social_meta = json.loads(social_path.read_text(encoding="utf-8")) if social_path.exists() else {}
    yt_meta = json.loads(yt_path.read_text(encoding="utf-8")) if yt_path.exists() else {}
    ep_meta = json.loads(ep_path.read_text(encoding="utf-8")) if ep_path.exists() else {}

    yt_title = social_meta.get("youtubeTitle") or yt_meta.get("title") or f"{ep_meta.get('title', ep_dir.name)} #Shorts"
    yt_desc = social_meta.get("youtubeDescription") or yt_meta.get("description") or yt_title
    ig_caption = social_meta.get("instagramCaption") or yt_desc
    tags = social_meta.get("tags") or yt_meta.get("tags") or ["AsianMystery", "Horror", "Unsolved", "Shorts"]
    category_id = str(social_meta.get("youtubeCategoryId") or yt_meta.get("categoryId") or "24")
    privacy = privacy_override or social_meta.get("youtubePrivacy") or yt_meta.get("privacyStatus") or "unlisted"
    audio_name = social_meta.get("instagramAudioName") or f"{ep_meta.get('title', 'Asian Mystery')} — Original Score"

    srt_path = ep_dir / "subtitles.srt"
    if not srt_path.exists():
        srt_path = None

    slug = ep_meta.get("slug") or ep_dir.name
    cover_candidates = [
        REPO_ROOT / "public" / "episodes" / slug / "scenes" / "scene_01.jpg",
        REPO_ROOT / "public" / "episodes" / slug / "scenes" / "scene_01.png",
    ]
    cover_path = next((p for p in cover_candidates if p.exists()), None)

    payload = {
        "platforms": platforms,
        "title": yt_title[:100],
        "youtube_title": yt_title[:100],
        "description": yt_desc[:5000],
        "youtube_description": yt_desc[:5000],
        "instagram_description": ig_caption[:2200],
        "tags": tags[:30],
        "categoryId": category_id,
        "privacyStatus": privacy,
        "media_type": "REELS",
        "share_to_feed": "true",
        "audio_name": audio_name[:60],
        "selfDeclaredMadeForKids": "false",
        "containsSyntheticMedia": "true",
        "is_ai_generated": "true",
        "defaultLanguage": "en",
        "defaultAudioLanguage": "en",
    }
    return video_path, srt_path, cover_path, payload


def poll_upload_status(api_key: str, request_id: str, timeout_s: int = 240) -> dict[str, Any]:
    """Poll Upload-Post status endpoint until background processing completes."""
    deadline = time.time() + timeout_s
    last_data: dict[str, Any] = {}
    while time.time() < deadline:
        resp = requests.get(
            f"{API_BASE}/uploadposts/status",
            params={"request_id": request_id},
            headers=_auth_headers(api_key),
            timeout=30,
        )
        if resp.status_code == 200:
            last_data = resp.json()
            status = str(last_data.get("status", "")).lower()
            if status in {"completed", "failed", "error", "partial"}:
                return last_data
        time.sleep(5)
    return last_data or {"request_id": request_id, "status": "in_progress"}


def publish_episode(
    ep_dir: Path,
    api_key: str,
    username: str,
    platforms: list[str],
    privacy_override: str | None = None,
    scheduled_date: str | None = None,
    wait_for_completion: bool = True,
) -> dict[str, Any]:
    """Upload one episode simultaneously to all requested platforms."""
    video_path, srt_path, cover_path, meta = load_social_payload(ep_dir, platforms, privacy_override)

    # Multipart form fields (using list of tuples so repeated platform[] and tags[] work cleanly)
    form_fields: list[tuple[str, str]] = [
        ("user", username),
        ("title", meta["title"]),
        ("youtube_title", meta["youtube_title"]),
        ("description", meta["description"]),
        ("youtube_description", meta["youtube_description"]),
        ("instagram_description", meta["instagram_description"]),
        ("categoryId", meta["categoryId"]),
        ("privacyStatus", meta["privacyStatus"]),
        ("media_type", meta["media_type"]),
        ("share_to_feed", meta["share_to_feed"]),
        ("audio_name", meta["audio_name"]),
        ("selfDeclaredMadeForKids", meta["selfDeclaredMadeForKids"]),
        ("containsSyntheticMedia", meta["containsSyntheticMedia"]),
        ("is_ai_generated", meta["is_ai_generated"]),
        ("defaultLanguage", meta["defaultLanguage"]),
        ("defaultAudioLanguage", meta["defaultAudioLanguage"]),
        ("async_upload", "true"),
    ]
    for p in platforms:
        form_fields.append(("platform[]", p))
    for tag in meta["tags"]:
        form_fields.append(("tags[]", tag))
    if scheduled_date:
        form_fields.append(("scheduled_date", scheduled_date))

    # Deterministic idempotency key per episode + platforms + privacy + day
    idem_seed = f"{ep_dir.name}:{','.join(sorted(platforms))}:{meta['privacyStatus']}:{int(time.time() // 3600)}"
    idem_key = hashlib.sha256(idem_seed.encode()).hexdigest()[:24]

    open_handles = []
    files_payload: list[tuple[str, tuple[str, Any, str]]] = []
    try:
        vf = video_path.open("rb")
        open_handles.append(vf)
        files_payload.append(("video", (f"{ep_dir.name}.mp4", vf, "video/mp4")))

        if srt_path and "youtube" in platforms:
            sf = srt_path.open("rb")
            open_handles.append(sf)
            files_payload.append(("youtube_subtitle_file", ("subtitles.srt", sf, "application/x-subrip")))
            form_fields.append(("youtube_subtitle_language", "en"))
            form_fields.append(("youtube_subtitle_name", ""))

        if cover_path and "instagram" in platforms:
            cf = cover_path.open("rb")
            open_handles.append(cf)
            mime = "image/jpeg" if cover_path.suffix.lower() in {".jpg", ".jpeg"} else "image/png"
            files_payload.append(("cover_image", (cover_path.name, cf, mime)))

        resp = requests.post(
            f"{API_BASE}/upload",
            headers=_auth_headers(api_key, {"Idempotency-Key": idem_key}),
            data=form_fields,
            files=files_payload,
            timeout=300,
        )
    finally:
        for h in open_handles:
            h.close()

    if resp.status_code not in (200, 201, 202):
        raise RuntimeError(f"Upload-Post error ({resp.status_code}): {resp.text}")

    result = resp.json()
    req_id = result.get("request_id") or result.get("job_id")
    if wait_for_completion and req_id and not scheduled_date:
        print(f"    Queued (request_id={req_id}). Waiting for YouTube & Instagram processing...")
        final_status = poll_upload_status(api_key, str(req_id))
        result = {"initial": result, "final": final_status}

    (ep_dir / "social_publish_result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish Asian Mystery episodes simultaneously to YouTube Shorts & Instagram Reels.")
    parser.add_argument("episode_dirs", nargs="*", type=Path, help="Episode directories (e.g. episodes/01-beijing-bus-375)")
    parser.add_argument("--all", action="store_true", help="Publish all rendered episodes in episodes/*/")
    parser.add_argument("--platforms", default="youtube,instagram", help="Comma-separated platforms (default: youtube,instagram)")
    parser.add_argument("--user", default=None, help="Upload-Post profile username (auto-detected if omitted)")
    parser.add_argument("--privacy", choices=["public", "unlisted", "private"], default=None, help="YouTube privacy override")
    parser.add_argument("--schedule", default=None, help="Optional ISO-8601 future publish time (e.g. 2026-12-28T14:00:00Z)")
    parser.add_argument("--no-wait", action="store_true", help="Return immediately after queueing async upload")
    parser.add_argument("--dry-run", action="store_true", help="Validate files and payloads without uploading")
    parser.add_argument("--check-profile", action="store_true", help="Check connected Upload-Post profile and linked accounts")
    args = parser.parse_args()

    platforms = [p.strip().lower() for p in args.platforms.split(",") if p.strip()]

    if args.check_profile:
        api_key = get_api_key()
        user, connected = discover_profile(api_key, preferred_user=args.user or os.getenv("UPLOAD_POST_USER"))
        print(json.dumps({"profile": user, "connectedPlatforms": connected}, indent=2))
        return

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
            video_path, srt_path, cover_path, meta = load_social_payload(ep_dir, platforms, args.privacy)
            preview.append(
                {
                    "episode": ep_dir.name,
                    "video": str(video_path.relative_to(REPO_ROOT)),
                    "sizeMB": round(video_path.stat().st_size / (1024 * 1024), 2),
                    "subtitles": str(srt_path.relative_to(REPO_ROOT)) if srt_path else None,
                    "instagramCover": str(cover_path.relative_to(REPO_ROOT)) if cover_path else None,
                    "platforms": platforms,
                    "youtubeTitle": meta["youtube_title"],
                    "youtubePrivacy": meta["privacyStatus"],
                    "instagramCaptionPreview": meta["instagram_description"][:110] + "...",
                }
            )
        print(json.dumps({"dryRun": True, "episodes": preview}, indent=2))
        return

    api_key = get_api_key()
    username, connected = discover_profile(api_key, preferred_user=args.user or os.getenv("UPLOAD_POST_USER"))
    print(f"Connected Upload-Post profile: '{username}' (linked accounts: {', '.join(connected) or 'none'})")

    missing = [p for p in platforms if connected and p not in connected]
    if missing:
        print(f"WARNING: Profile '{username}' does not currently list {missing} as connected. Connected: {connected}")

    all_results = {}
    for ep_dir in targets:
        print(f"\nPublishing {ep_dir.name} -> {', '.join(platforms)}...")
        all_results[ep_dir.name] = publish_episode(
            ep_dir=ep_dir,
            api_key=api_key,
            username=username,
            platforms=platforms,
            privacy_override=args.privacy,
            scheduled_date=args.schedule,
            wait_for_completion=not args.no_wait,
        )

    print("\nPublish Summary:")
    print(json.dumps(all_results, indent=2))


if __name__ == "__main__":
    main()

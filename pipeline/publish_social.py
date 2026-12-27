#!/usr/bin/env python3
"""
Unified One-Key Viral Publisher for YouTube Shorts + Instagram Reels.

Just provide ONE key (UPLOAD_POST_API_KEY) from https://app.upload-post.com:
  - Auto-discovers or auto-creates your Upload-Post profile (`--setup` / automatic on upload)
  - Verifies connected YouTube & Instagram accounts (and generates a connect link if needed)
  - Uploads simultaneously to YouTube Shorts + Instagram Reels with:
      * High-CTR curiosity-gap YouTube Shorts title + SEO description + tags
      * Automatic English .srt closed captions on YouTube (search indexing + accessibility)
      * Dwell-time-optimized Instagram Reels caption (hook above fold + save CTA + targeted SEO tags)
      * Custom 9:16 cinema cover image for Reels & YouTube thumbnail
      * Automated engagement-driving FIRST COMMENT on both YouTube and Instagram
      * Transparent AI-content disclosure flags + idempotency keys + status polling

Usage:
  .venv/bin/python pipeline/publish_social.py --setup
  .venv/bin/python pipeline/publish_social.py --all --dry-run
  .venv/bin/python pipeline/publish_social.py --all --privacy public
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
DEFAULT_PROFILE_NAME = "asian-mystery-studio"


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
            "UPLOAD_POST_API_KEY is not set. Save your key in the secure credential prompt or in .env."
        )
    return key


def list_profiles(api_key: str) -> list[dict[str, Any]]:
    resp = requests.get(
        f"{API_BASE}/uploadposts/users",
        headers=_auth_headers(api_key),
        timeout=30,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Failed to fetch Upload-Post profiles ({resp.status_code}): {resp.text}")
    data = resp.json()
    return data.get("profiles") or data.get("users") or (data if isinstance(data, list) else [])


def ensure_profile(api_key: str, preferred_user: str | None = None) -> tuple[str, list[str]]:
    """
    Auto-discover an existing connected profile, or create DEFAULT_PROFILE_NAME automatically
    if the Upload-Post account has no profile yet.
    """
    profiles = list_profiles(api_key)

    if not profiles:
        target_name = preferred_user or DEFAULT_PROFILE_NAME
        create_resp = requests.post(
            f"{API_BASE}/uploadposts/users",
            headers=_auth_headers(api_key, {"Content-Type": "application/json"}),
            json={"username": target_name},
            timeout=30,
        )
        if create_resp.status_code not in (200, 201):
            raise RuntimeError(f"Failed to auto-create Upload-Post profile '{target_name}': {create_resp.text}")
        return target_name, []

    chosen = None
    if preferred_user:
        for p in profiles:
            if p.get("username") == preferred_user or p.get("user") == preferred_user:
                chosen = p
                break
    if not chosen:
        # Prefer profile that has both youtube + instagram connected, else either, else first
        best_score = -1
        for p in profiles:
            socials = p.get("social_accounts") or {}
            connected = [k for k, v in socials.items() if v]
            score = (2 if "youtube" in connected else 0) + (2 if "instagram" in connected else 0) + len(connected)
            if score > best_score:
                best_score = score
                chosen = p

    username = str(chosen.get("username") or chosen.get("user"))
    socials = chosen.get("social_accounts") or {}
    connected = [k for k, v in socials.items() if v]
    return username, connected


def generate_connect_url(api_key: str, username: str, platforms: list[str]) -> str | None:
    """Ask Upload-Post for a hosted OAuth link to connect YouTube & Instagram in one click."""
    try:
        resp = requests.post(
            f"{API_BASE}/uploadposts/users/generate-jwt",
            headers=_auth_headers(api_key, {"Content-Type": "application/json"}),
            json={"username": username, "platforms": platforms},
            timeout=30,
        )
        if resp.status_code in (200, 201):
            data = resp.json()
            return data.get("access_url") or data.get("url") or data.get("connect_url")
    except Exception:
        pass
    return None


def load_social_payload(
    ep_dir: Path,
    platforms: list[str],
    privacy_override: str | None = None,
) -> tuple[Path, Path | None, Path | None, dict[str, Any]]:
    """Load video, SRT captions, cover image, and viral Shorts + Reels metadata."""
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
    yt_first_comment = social_meta.get("youtubeFirstComment") or ep_meta.get("closingQuestion", "")
    ig_first_comment = social_meta.get("instagramFirstComment") or yt_first_comment
    tags = social_meta.get("tags") or yt_meta.get("tags") or ["AsianMystery", "UnsolvedMystery", "Horror", "Shorts"]
    category_id = str(social_meta.get("youtubeCategoryId") or yt_meta.get("categoryId") or "24")
    privacy = privacy_override or social_meta.get("youtubePrivacy") or yt_meta.get("privacyStatus") or "public"
    audio_name = social_meta.get("instagramAudioName") or f"{ep_meta.get('title', 'Asian Mystery')} — Original Score"

    srt_path = ep_dir / "subtitles.srt"
    if not srt_path.exists():
        srt_path = None

    slug = ep_meta.get("slug") or ep_dir.name
    preferred_cover = social_meta.get("coverScene", "scene_01")
    cover_candidates = [
        REPO_ROOT / "public" / "episodes" / slug / "scenes" / f"{preferred_cover}.jpg",
        REPO_ROOT / "public" / "episodes" / slug / "scenes" / f"{preferred_cover}.png",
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
        "youtube_first_comment": yt_first_comment[:1000],
        "instagram_first_comment": ig_first_comment[:1000],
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
    video_path, srt_path, cover_path, meta = load_social_payload(ep_dir, platforms, privacy_override)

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
    if meta["youtube_first_comment"]:
        form_fields.append(("youtube_first_comment", meta["youtube_first_comment"]))
    if meta["instagram_first_comment"]:
        form_fields.append(("instagram_first_comment", meta["instagram_first_comment"]))

    for p in platforms:
        form_fields.append(("platform[]", p))
    for tag in meta["tags"]:
        form_fields.append(("tags[]", tag))
    if scheduled_date:
        form_fields.append(("scheduled_date", scheduled_date))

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

        if cover_path:
            mime = "image/jpeg" if cover_path.suffix.lower() in {".jpg", ".jpeg"} else "image/png"
            if "instagram" in platforms:
                cf_ig = cover_path.open("rb")
                open_handles.append(cf_ig)
                files_payload.append(("cover_image", (cover_path.name, cf_ig, mime)))
            if "youtube" in platforms:
                cf_yt = cover_path.open("rb")
                open_handles.append(cf_yt)
                files_payload.append(("thumbnail", (cover_path.name, cf_yt, mime)))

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
        print(f"    Queued (request_id={req_id}). Waiting for YouTube Shorts & Instagram Reels processing...")
        final_status = poll_upload_status(api_key, str(req_id))
        result = {"initial": result, "final": final_status}

    (ep_dir / "social_publish_result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="One-key YouTube Shorts + Instagram Reels viral publisher.")
    parser.add_argument("episode_dirs", nargs="*", type=Path, help="Episode directories (e.g. episodes/01-beijing-bus-375)")
    parser.add_argument("--all", action="store_true", help="Publish all rendered episodes in episodes/*/")
    parser.add_argument("--platforms", default="youtube,instagram", help="Comma-separated platforms (default: youtube,instagram)")
    parser.add_argument("--user", default=None, help="Upload-Post profile username (auto-detected/created if omitted)")
    parser.add_argument("--privacy", choices=["public", "unlisted", "private"], default=None, help="YouTube privacy override")
    parser.add_argument("--schedule", default=None, help="Optional ISO-8601 future publish time")
    parser.add_argument("--no-wait", action="store_true", help="Return immediately after queueing async upload")
    parser.add_argument("--dry-run", action="store_true", help="Validate files & viral payloads without uploading")
    parser.add_argument("--setup", "--check-profile", dest="setup", action="store_true", help="Auto-create/verify profile and show connect URL if needed")
    args = parser.parse_args()

    platforms = [p.strip().lower() for p in args.platforms.split(",") if p.strip()]

    if args.setup:
        api_key = get_api_key()
        user, connected = ensure_profile(api_key, preferred_user=args.user or os.getenv("UPLOAD_POST_USER"))
        missing = [p for p in platforms if p not in connected]
        connect_url = generate_connect_url(api_key, user, platforms) if missing else None
        print(
            json.dumps(
                {
                    "profile": user,
                    "connectedPlatforms": connected,
                    "missingPlatforms": missing,
                    "ready": len(missing) == 0,
                    "connectUrl": connect_url or ("https://app.upload-post.com/manage-users" if missing else None),
                },
                indent=2,
            )
        )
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
                    "coverFrame": str(cover_path.relative_to(REPO_ROOT)) if cover_path else None,
                    "platforms": platforms,
                    "youtubeTitle": meta["youtube_title"],
                    "youtubeTitleChars": len(meta["youtube_title"]),
                    "youtubePrivacy": meta["privacyStatus"],
                    "youtubeFirstComment": meta["youtube_first_comment"],
                    "instagramCaptionHook": meta["instagram_description"].splitlines()[0],
                    "instagramFirstComment": meta["instagram_first_comment"],
                }
            )
        print(json.dumps({"dryRun": True, "episodes": preview}, indent=2))
        return

    api_key = get_api_key()
    username, connected = ensure_profile(api_key, preferred_user=args.user or os.getenv("UPLOAD_POST_USER"))
    print(f"Connected Upload-Post profile: '{username}' (linked: {', '.join(connected) or 'none'})")

    missing = [p for p in platforms if p not in connected]
    if missing:
        connect_url = generate_connect_url(api_key, username, platforms) or "https://app.upload-post.com/manage-users"
        raise RuntimeError(
            f"Profile '{username}' is missing connected account(s): {missing}.\n"
            f"Connect them in one click here, then re-run upload: {connect_url}"
        )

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

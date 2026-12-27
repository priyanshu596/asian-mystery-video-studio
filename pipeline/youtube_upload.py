#!/usr/bin/env python3
"""
YouTube Data API v3 Resumable Uploader for Asian Mystery Video Studio.

Supports three authentication modes:
  1. Quick single-session OAuth token:
       YOUTUBE_ACCESS_TOKEN (e.g. from https://developers.google.com/oauthplayground/)
  2. Permanent automated OAuth refresh flow (recommended for ongoing channel publishing):
       YOUTUBE_CLIENT_ID + YOUTUBE_CLIENT_SECRET + YOUTUBE_REFRESH_TOKEN
  3. Local interactive desktop OAuth bootstrap (--auth-local with client_secrets.json)

Usage:
  .venv/bin/python pipeline/youtube_upload.py episodes/01-beijing-bus-375 --dry-run
  .venv/bin/python pipeline/youtube_upload.py episodes/01-beijing-bus-375 --privacy unlisted
  .venv/bin/python pipeline/youtube_upload.py --all --privacy public
"""

from __future__ import annotations

import argparse
import http.server
import json
import os
import secrets
import sys
import urllib.parse
import webbrowser
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv


REPO_ROOT = Path(__file__).resolve().parent.parent
YOUTUBE_SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]
CHUNK_SIZE = 8 * 1024 * 1024  # 8 MB resumable chunks (multiple of 256 KB)


def get_access_token() -> str:
    """Resolve a valid YouTube OAuth 2.0 Bearer token from env (prefers permanent refresh token)."""
    load_dotenv(REPO_ROOT / ".env")

    client_id = os.getenv("YOUTUBE_CLIENT_ID", "").strip()
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET", "").strip()
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN", "").strip()

    if client_id and client_secret and refresh_token:
        resp = requests.post(
            "https://oauth2.googleapis.com/token",
            json={
                "client_id": client_id,
                "client_secret": client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            },
            timeout=30,
        )
        if resp.status_code != 200:
            raise RuntimeError(f"Failed to refresh YouTube OAuth token ({resp.status_code}): {resp.text}")
        return resp.json()["access_token"]

    direct_token = os.getenv("YOUTUBE_ACCESS_TOKEN", "").strip()
    if direct_token:
        return direct_token

    raise RuntimeError(
        "No YouTube credentials configured. Set YOUTUBE_CLIENT_ID + YOUTUBE_CLIENT_SECRET + "
        "YOUTUBE_REFRESH_TOKEN (permanent), or YOUTUBE_ACCESS_TOKEN."
    )


def verify_channel(access_token: str) -> dict[str, Any]:
    """Verify token validity and return connected YouTube channel metadata."""
    resp = requests.get(
        "https://www.googleapis.com/youtube/v3/channels",
        params={"part": "snippet,statistics", "mine": "true"},
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=30,
    )
    if resp.status_code != 200:
        # Some tokens are scoped only to youtube.upload (not youtube.readonly)
        return {"verified": False, "note": f"Channel lookup skipped (HTTP {resp.status_code})"}
    items = resp.json().get("items", [])
    if not items:
        raise RuntimeError("Authenticated Google account has no YouTube channel yet. Create one at youtube.com first.")
    ch = items[0]
    return {
        "verified": True,
        "channelId": ch["id"],
        "title": ch["snippet"]["title"],
        "customUrl": ch["snippet"].get("customUrl", ""),
    }


def load_episode_publish_payload(ep_dir: Path, privacy_override: str | None = None) -> tuple[Path, dict[str, Any]]:
    """Load video path and YouTube snippet/status payload from social.json, youtube.json, or episode.json."""
    video_path = ep_dir / "output.mp4"
    if not video_path.exists():
        raise FileNotFoundError(f"Rendered video not found: {video_path}")

    social_meta_path = ep_dir / "social.json"
    yt_meta_path = ep_dir / "youtube.json"
    ep_meta_path = ep_dir / "episode.json"

    if social_meta_path.exists():
        sm = json.loads(social_meta_path.read_text(encoding="utf-8"))
        meta = {
            "title": sm["youtubeTitle"],
            "description": sm["youtubeDescription"],
            "tags": sm.get("tags", []),
            "categoryId": str(sm.get("youtubeCategoryId", "24")),
            "privacyStatus": sm.get("youtubePrivacy", "public"),
            "defaultLanguage": "en",
        }
    elif yt_meta_path.exists():
        meta = json.loads(yt_meta_path.read_text(encoding="utf-8"))
    elif ep_meta_path.exists():
        ep = json.loads(ep_meta_path.read_text(encoding="utf-8"))
        meta = {
            "title": f"{ep['title']} ({ep['country']}, {ep['year']}) #Shorts",
            "description": (
                f"{ep['subtitle']}\n\n"
                f"Location: {ep['region']}, {ep['country']} ({ep['coordinates']})\n"
                f"Status: {ep.get('caseStatus', 'UNSOLVED')}\n\n"
                f"{ep.get('closingQuestion', '')}\n\n"
                "#Shorts #AsianMystery #UnsolvedMystery #HorrorStories"
            ),
            "tags": ["Asian Mystery", "Unsolved Mystery", ep["country"], "Horror", "Documentary", "Shorts"],
            "categoryId": "24",
            "privacyStatus": "unlisted",
            "defaultLanguage": "en",
        }
    else:
        raise FileNotFoundError(f"Neither social.json, youtube.json nor episode.json found in {ep_dir}")

    privacy = privacy_override or meta.get("privacyStatus", "unlisted")
    if privacy not in {"public", "unlisted", "private"}:
        raise ValueError(f"Invalid privacy status: {privacy}")

    payload = {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta["description"][:5000],
            "tags": meta.get("tags", [])[:30],
            "categoryId": str(meta.get("categoryId", "24")),
            "defaultLanguage": meta.get("defaultLanguage", "en"),
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    return video_path, payload


def post_first_comment(video_id: str, comment_text: str, access_token: str) -> str | None:
    """Post an engagement-boosting top-level first comment via YouTube Data API v3 (50 quota units)."""
    resp = requests.post(
        "https://www.googleapis.com/youtube/v3/commentThreads",
        params={"part": "snippet"},
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        json={
            "snippet": {
                "videoId": video_id,
                "topLevelComment": {"snippet": {"textOriginal": comment_text}},
            }
        },
        timeout=30,
    )
    if resp.status_code in (200, 201):
        return resp.json().get("id")
    return None


def upload_video_resumable(
    video_path: Path,
    payload: dict[str, Any],
    access_token: str,
) -> dict[str, Any]:
    """Upload an MP4 file using YouTube Data API v3 resumable chunked upload."""
    file_size = video_path.stat().st_size
    init_headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Length": str(file_size),
        "X-Upload-Content-Type": "video/mp4",
    }
    init_resp = requests.post(
        "https://www.googleapis.com/upload/youtube/v3/videos",
        params={"uploadType": "resumable", "part": "snippet,status"},
        headers=init_headers,
        data=json.dumps(payload).encode("utf-8"),
        timeout=60,
    )
    if init_resp.status_code not in (200, 201):
        raise RuntimeError(f"YouTube upload initiation failed ({init_resp.status_code}): {init_resp.text}")

    upload_url = init_resp.headers.get("Location")
    if not upload_url:
        raise RuntimeError("YouTube API did not return a resumable upload Location header.")

    with video_path.open("rb") as f:
        offset = 0
        while offset < file_size:
            chunk = f.read(CHUNK_SIZE)
            end = offset + len(chunk) - 1
            chunk_headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Length": str(len(chunk)),
                "Content-Type": "video/mp4",
                "Content-Range": f"bytes {offset}-{end}/{file_size}",
            }
            resp = requests.put(upload_url, headers=chunk_headers, data=chunk, timeout=180)
            if resp.status_code in (200, 201):
                result = resp.json()
                video_id = result["id"]
                return {
                    "videoId": video_id,
                    "watchUrl": f"https://www.youtube.com/watch?v={video_id}",
                    "shortsUrl": f"https://www.youtube.com/shorts/{video_id}",
                    "studioUrl": f"https://studio.youtube.com/video/{video_id}/edit",
                    "privacyStatus": result.get("status", {}).get("privacyStatus"),
                    "title": result.get("snippet", {}).get("title"),
                }
            if resp.status_code == 308:
                offset = end + 1
                pct = round((offset / file_size) * 100, 1)
                print(f"    Uploaded {pct}% ({offset // (1024 * 1024)}/{file_size // (1024 * 1024)} MB)...")
                continue
            raise RuntimeError(f"Chunk upload failed ({resp.status_code}): {resp.text}")

    raise RuntimeError("Upload loop exited without receiving final video metadata.")


def run_local_oauth_bootstrap(client_secrets_path: Path) -> None:
    """Interactive desktop browser OAuth helper to mint a permanent YOUTUBE_REFRESH_TOKEN."""
    cfg = json.loads(client_secrets_path.read_text(encoding="utf-8"))
    block = cfg.get("installed") or cfg.get("web")
    if not block:
        raise RuntimeError("client_secrets.json must contain an 'installed' or 'web' OAuth client block.")

    client_id = block["client_id"]
    client_secret = block["client_secret"]
    redirect_uri = "http://127.0.0.1:8765/callback"
    state = secrets.token_urlsafe(16)
    captured: dict[str, str] = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            if qs.get("state", [""])[0] == state and "code" in qs:
                captured["code"] = qs["code"][0]
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"YouTube authorization complete! You may close this tab.")
            else:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Authorization failed or canceled.")

        def log_message(self, format: str, *args: Any) -> None:
            return

    auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": " ".join(YOUTUBE_SCOPES),
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        }
    )
    server = http.server.HTTPServer(("127.0.0.1", 8765), Handler)
    print(f"Open this URL in your browser to authorize your YouTube channel:\n{auth_url}")
    webbrowser.open(auth_url)
    server.handle_request()

    if "code" not in captured:
        raise RuntimeError("Did not receive OAuth authorization code.")

    token_resp = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": captured["code"],
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        },
        timeout=30,
    )
    token_resp.raise_for_status()
    tokens = token_resp.json()
    print("\nAdd these values to your local .env file (never commit .env!):")
    print(f"YOUTUBE_CLIENT_ID={client_id}")
    print(f"YOUTUBE_CLIENT_SECRET={client_secret}")
    print(f"YOUTUBE_REFRESH_TOKEN={tokens.get('refresh_token', '<missing>')}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload rendered Asian Mystery episodes to YouTube.")
    parser.add_argument("episode_dirs", nargs="*", type=Path, help="Episode directories (e.g. episodes/01-beijing-bus-375)")
    parser.add_argument("--all", action="store_true", help="Upload all rendered episodes in episodes/*/")
    parser.add_argument("--privacy", choices=["public", "unlisted", "private"], default=None)
    parser.add_argument("--dry-run", action="store_true", help="Validate video files & metadata without uploading")
    parser.add_argument("--auth-local", type=Path, default=None, help="Path to Google OAuth client_secrets.json for local bootstrap")
    args = parser.parse_args()

    if args.auth_local:
        run_local_oauth_bootstrap(args.auth_local)
        return

    targets: list[Path] = []
    if args.all:
        targets = sorted(p.parent for p in (REPO_ROOT / "episodes").glob("*/output.mp4"))
    else:
        targets = [p.resolve() for p in args.episode_dirs]

    if not targets:
        parser.print_help()
        sys.exit(1)

    prepared: list[tuple[Path, Path, dict[str, Any]]] = []
    for ep_dir in targets:
        video_path, payload = load_episode_publish_payload(ep_dir, privacy_override=args.privacy)
        prepared.append((ep_dir, video_path, payload))

    if args.dry_run:
        summary = [
            {
                "episode": ep_dir.name,
                "video": str(video_path.relative_to(REPO_ROOT)),
                "sizeMB": round(video_path.stat().st_size / (1024 * 1024), 2),
                "title": payload["snippet"]["title"],
                "privacyStatus": payload["status"]["privacyStatus"],
                "tagCount": len(payload["snippet"]["tags"]),
            }
            for ep_dir, video_path, payload in prepared
        ]
        print(json.dumps({"dryRun": True, "episodes": summary}, indent=2))
        return

    token = get_access_token()
    ch = verify_channel(token)
    if ch.get("verified"):
        print(f"Connected YouTube channel: {ch['title']} ({ch.get('customUrl') or ch['channelId']})")
    else:
        print(f"Auth ready ({ch.get('note')})")

    results = []
    for ep_dir, video_path, payload in prepared:
        print(f"\nUploading '{payload['snippet']['title']}' ({video_path.name}) as {payload['status']['privacyStatus']}...")
        res = upload_video_resumable(video_path, payload, token)
        results.append(res)
        (ep_dir / "youtube_upload_result.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        print(f"  ✓ Uploaded: {res['shortsUrl']}  (Studio: {res['studioUrl']})")

    print("\nUpload Summary:")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

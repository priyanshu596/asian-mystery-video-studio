---
name: youtube-publishing
description: YouTube Shorts and documentary publishing skill for Asian Mystery Video Studio. Use when crafting click-worthy yet authentic mystery titles/descriptions/tags, configuring YouTube Data API v3 OAuth credentials, dry-running metadata, or uploading rendered episodes via pipeline/youtube_upload.py.
---

# YouTube Channel Publishing Workflow

Publish rendered 1080×1920 Shorts or 16:9 documentary episodes directly to YouTube via the **YouTube Data API v3** (`pipeline/youtube_upload.py`).

## 1. Metadata Standards (`episodes/<slug>/youtube.json`)
- **Title**: Max 70–85 characters (API cap 100). Lead with the concrete anomaly + location/year + `#Shorts` for vertical episodes. Avoid ALL-CAPS clickbait.
- **Description**: Open with a 2-sentence hook matching the video's cold open, followed by the archival case dossier (`Location`, `Coordinates`, `Status`), a comment-driving question, and 6–9 focused hashtags.
- **Safety Default**: Always default `privacyStatus` to `"unlisted"` (or `"private"`) unless the user explicitly asks to publish `"public"` immediately.

## 2. Authentication Modes
1. **Quick Token Mode (fast single-session upload)**:
   - Obtain a short-lived OAuth 2.0 access token with scope `https://www.googleapis.com/auth/youtube.upload` (and optionally `youtube.readonly`) from Google OAuth 2.0 Playground (`https://developers.google.com/oauthplayground/`).
   - Export `YOUTUBE_ACCESS_TOKEN` securely (never commit to git).
2. **Permanent Channel Automation (recommended)**:
   - Create an OAuth 2.0 Desktop client in Google Cloud Console with **YouTube Data API v3** enabled, download `client_secrets.json`, and run:
     ```bash
     .venv/bin/python pipeline/youtube_upload.py --auth-local client_secrets.json
     ```
   - Save `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, and `YOUTUBE_REFRESH_TOKEN` in `.env`.

## 3. Commands
```bash
# Dry-run validate all rendered episodes & YouTube metadata
.venv/bin/python pipeline/youtube_upload.py --all --dry-run

# Upload both episodes as Unlisted (safe review before going Public)
.venv/bin/python pipeline/youtube_upload.py --all --privacy unlisted

# Upload a single episode directly as Public
.venv/bin/python pipeline/youtube_upload.py episodes/01-beijing-bus-375 --privacy public
```

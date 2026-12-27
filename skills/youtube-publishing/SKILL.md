---
name: youtube-publishing
description: One-key simultaneous YouTube Shorts + Instagram Reels publishing skill for Asian Mystery Video Studio. Uses Upload-Post (pipeline/publish_social.py) with a single UPLOAD_POST_API_KEY so saying "upload" publishes to both YouTube Shorts and Instagram Reels at once, with direct YouTube Data API v3 (pipeline/youtube_upload.py) also available.
---

# Simultaneous YouTube Shorts & Instagram Reels Publishing

## Recommended: One-Key Dual Publishing (`pipeline/publish_social.py`)

Connect **both** your **YouTube channel** and **Instagram (Business or Creator) account** once at https://app.upload-post.com (free tier: 10 uploads/month, no credit card, no Google/Meta developer app setup). Then save your single **`UPLOAD_POST_API_KEY`**.

The script automatically discovers your connected profile username via `GET /api/uploadposts/users` and uploads every video to **YouTube Shorts + Instagram Reels in one call**, including:
- Shorts-tuned title, description, tags, category, and `.srt` closed captions on YouTube
- Reels-tuned caption, custom 35mm cinema cover image, and original score audio name on Instagram
- Transparent AI-content disclosure flags (`containsSyntheticMedia` / `is_ai_generated`)

### Commands
```bash
# Verify your connected YouTube + Instagram accounts
.venv/bin/python pipeline/publish_social.py --check-profile

# Dry-run validate both episodes before publishing
.venv/bin/python pipeline/publish_social.py --all --dry-run

# Publish all rendered episodes simultaneously to YouTube Shorts + Instagram Reels
.venv/bin/python pipeline/publish_social.py --all --platforms youtube,instagram --privacy public

# Publish with YouTube set to unlisted for review (Instagram Reels publishes live)
.venv/bin/python pipeline/publish_social.py --all --platforms youtube,instagram --privacy unlisted
```

## Direct YouTube-Only Alternative (`pipeline/youtube_upload.py`)
If you ever want direct YouTube Data API v3 uploads without Upload-Post, use `pipeline/youtube_upload.py` with `YOUTUBE_ACCESS_TOKEN` or `YOUTUBE_CLIENT_ID` / `YOUTUBE_CLIENT_SECRET` / `YOUTUBE_REFRESH_TOKEN`.

---
name: viral-growth-publishing
description: Viral Shorts & Reels packaging, caption copywriting, cover-frame selection, first-comment engagement engineering, and one-key multi-platform publishing skill for Asian Mystery Video Studio. Use before uploading any episode to YouTube Shorts or Instagram Reels.
---

# Viral Shorts & Reels Packaging & One-Key Publishing

Every episode uploaded via `pipeline/publish_social.py` MUST ship with platform-native growth packaging in `episodes/<slug>/social.json` — never copy-paste a single bland caption across both networks.

## 1. YouTube Shorts Growth Formula
- **Title (`youtubeTitle`)**: **50–68 characters max** (so mobile never truncates the twist). Lead with a concrete curiosity gap or impossible fact + `#Shorts`. Never use vague titles like "Scary Story #1".
- **Description (`youtubeDescription`)**: First 2 lines repeat the hook with primary search keywords (country, location, year, case name). Include an archival case dossier block (`Coordinates`, `Status`), a comment prompt, and **6–8 focused hashtags**.
- **Search Tags (`tags`)**: 10–14 natural search queries viewers type into YouTube (`"Beijing Bus 375"`, `"India unsolved mystery"`, `"Roopkund lake mystery"`).
- **Closed Captions**: Automatically attach `subtitles.srt` as the default English caption track (`youtube_subtitle_file`) for YouTube semantic indexing and silent viewers.
- **First Comment (`youtubeFirstComment`)**: Automatically post a timestamped debate question right after upload to trigger early comment velocity.

## 2. Instagram Reels Growth Formula
- **Above-the-Fold Hook**: Line 1 of `instagramCaption` MUST be a <= 80-character punchy hook that makes viewers tap `...more` (reading the caption while the Reel loops boosts completion rate!).
- **Scannable Micro-Paragraphs**: 3–4 short 1–2 line paragraphs telling the mystery tension cleanly without spoiling the twist.
- **Save / Share CTA**: End with a direct low-friction action (`"Save this case file & send it to someone who loves late-night mysteries."`) — Saves and Shares are the #1 Reels ranking signals.
- **Targeted Hashtags**: **5–8 tight niche hashtags** (never 30 generic spam tags).
- **Cover Frame (`coverScene`)**: Pick the single highest-intrigue 35mm frame (e.g., doorway silhouettes in Ep 01, ancient skull in glacial meltwater in Ep 02) so the Instagram grid looks like an A24 documentary archive.
- **First Comment (`instagramFirstComment`)**: Add one extra chilling archival fact + a direct question to spark replies.

## 3. One-Key Setup & Instant Publishing
```bash
# Auto-create/verify Upload-Post profile & connected YouTube + Instagram accounts
.venv/bin/python pipeline/publish_social.py --setup

# Dry-run inspect titles, hooks, first comments, covers & captions
.venv/bin/python pipeline/publish_social.py --all --dry-run

# Publish all rendered episodes to both YouTube Shorts & Instagram Reels at once
.venv/bin/python pipeline/publish_social.py --all --privacy public
```

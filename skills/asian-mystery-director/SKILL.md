---
name: asian-mystery-director
description: Master end-to-end director skill for creating photorealistic Asian mystery, horror, unsolved case, and uncanny folklore videos in this repository. Chains asian-mystery-storytelling, photorealistic-cinema-prompting, horror-voice-and-soundscape, remotion-best-practices, motion-design-craft, audio-mixing, and video-qa into a reproducible episode production workflow.
---

# Asian Mystery Video Director (Master Pipeline Skill)

Use this skill whenever the user asks to create a new Asian mystery, horror, unsolved history, or uncanny folklore video in `asian-mystery-video-studio`.

## End-to-End Production Workflow

```
1. RESEARCH & SCRIPT  (asian-mystery-storytelling)
        ↓
2. VISUAL STORYBOARD  (photorealistic-cinema-prompting)
        ↓
3. VOICE & TIMING     (horror-voice-and-soundscape + pipeline/build_episode.py)
        ↓
4. SOUNDSCAPE & MIX   (audio-mixing + pipeline/build_soundscape.py)
        ↓
5. REMOTION COMPOSE   (remotion-best-practices + motion-design-craft + video-design)
        ↓
6. RENDER & VISUAL QA (remotion-render + video-qa + pipeline/qc_video.py)
```

## Step-by-Step Execution Checklist

1. **Choose or create an episode spec** in `episodes/<slug>/episode.json` (pick from `stories/catalog.json` or author a new case from China, India, Japan, Korea, or Southeast Asia).
2. **Generate photorealistic scene visuals** into `public/episodes/<slug>/scenes/scene_01.png` ... `scene_0N.png`:
   - Default zero-cost mode: generate 35mm cinema stills with your agent's image generator or `pipeline/generate_visuals.py` (supports Gemini Imagen / Fal FLUX Pro).
   - Pro motion mode: optionally animate keyframes with Kling / Veo / LTX-2 (`pipeline/generate_visuals.py --motion`).
3. **Synthesize narration, word-level captions, and horror soundscape**:
   ```bash
   .venv/bin/python pipeline/build_episode.py episodes/<slug>/episode.json
   ```
   This produces:
   - `public/episodes/<slug>/audio/narration_master.wav` (mastered studio narration)
   - `public/episodes/<slug>/audio/soundscape.wav` (place-specific dark ambient score + SFX cues)
   - `public/episodes/<slug>/audio/final_mix.mp3` (sidechain-ducked `-14 LUFS` master mix)
   - `public/episodes/<slug>/timeline.json` (exact audio-anchored scene frame timings + word-by-word caption timestamps)
4. **Render the cinematic MP4 via Remotion**:
   ```bash
   npx remotion render src/index.ts <CompositionId> episodes/<slug>/output.mp4 --codec=h264 --crf=18 --pixel-format=yuv420p
   ```
5. **Run automated Audio + Visual QA**:
   ```bash
   .venv/bin/python pipeline/qc_video.py episodes/<slug>/output.mp4 --contact-sheet episodes/<slug>/contact_sheet.jpg
   ```
   Inspect `contact_sheet.jpg` to verify:
   - Every shot has realistic lighting, rich contrast, zero watermarks or text glitches.
   - Subtitles sit cleanly inside the safe area (never clipped by Shorts/Reels UI margins).
   - Audio loudness is `-14 ± 1.5 LUFS` with zero clipping and zero silent dead stretches.

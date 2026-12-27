# AGENTS.md — Asian Mystery Video Studio

This repository is an agentic AI video production studio specialized in **realistic mystery, horror, unsolved historical cases, and uncanny folklore from China, India, and across Asia**.

## Installed Skills (`skills/`, mirrored at `.claude/skills/` and `.agents/skills/`)

### Domain Craft Skills (Custom)
- `asian-mystery-director` — Start here. End-to-end episode production workflow.
- `asian-mystery-storytelling` — 5-beat documentary dread scripting & cultural authenticity.
- `photorealistic-cinema-prompting` — 35mm documentary realism prompt bible (anti-AI-slop).
- `horror-voice-and-soundscape` — Voice direction, broadcast EQ, and 3-stem horror audio mixing.

### Best-in-Class GitHub Video Skills (Integrated)
- `remotion-best-practices`, `remotion-captions`, `remotion-render` (from `remotion-dev/skills`)
- `video-design`, `elevenlabs`, `ltx2` (from `digitalsamba/agent-video-toolkit`)
- `motion-design-craft`, `audio-mixing`, `video-qa` (from `iamaanahmad/agents-video-editing-skills`)

## Core Commands

```bash
# 1. Build narration + word-level captions + layered horror soundscape + audio-anchored timeline
.venv/bin/python pipeline/build_episode.py episodes/01-beijing-bus-375/episode.json

# 2. Preview interactively in Remotion Studio
npm run studio

# 3. Render final 1080p cinematic MP4
npm run render:ep1
npm run render:ep2

# 4. Run automated loudness, stream, black-frame & contact-sheet QA
.venv/bin/python pipeline/qc_video.py episodes/01-beijing-bus-375/output.mp4
```

## Non-Negotiable Quality Standards
1. **Audio-Anchored Timeline**: Never guess scene durations — derive every scene's frame length directly from synthesized narration audio + intentional breath pauses.
2. **35mm Photorealism**: No glossy CGI monsters, no cartoon skeletons, no synthetic neon washes. Motivated practical lighting and Kodak 35mm documentary textures only.
3. **Broadcast Mix**: Master narration with warmth EQ + gentle compression, sidechain-duck the dark ambient score beneath speech, and normalize the final mix to `-14 LUFS`.
4. **Always Inspect**: Generate a contact sheet (`pipeline/qc_video.py`) and inspect frames before shipping.

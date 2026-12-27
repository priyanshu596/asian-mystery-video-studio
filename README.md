# Asian Mystery Video Studio

An end-to-end **agentic AI video generation studio** for creating realistic, 35mm documentary-grade mystery, horror, unsolved historical cases, and uncanny folklore videos from **China, India, and across Asia**.

Built by combining the top open-source GitHub AI video agent skill ecosystems with custom domain-craft skills for Asian storytelling, anti-AI-slop photorealistic cinema prompting, studio voice directing, and procedural horror sound design.

---

## Included Sample Episodes (Ready to Watch)

| # | Episode | Country & Era | Category | Output | Contact Sheet |
|---|---|---|---|---|---|
| 01 | **The Midnight Bus 375** | China · Beijing (1995) | Uncanny Folklore | [`episodes/01-beijing-bus-375/output.mp4`](episodes/01-beijing-bus-375/output.mp4) | [`contact_sheet.jpg`](episodes/01-beijing-bus-375/contact_sheet.jpg) |
| 02 | **Roopkund: The Skeleton Lake** | India · Uttarakhand (1942) | Unsolved Historical Mystery | [`episodes/02-roopkund-skeleton-lake/output.mp4`](episodes/02-roopkund-skeleton-lake/output.mp4) | [`contact_sheet.jpg`](episodes/02-roopkund-skeleton-lake/contact_sheet.jpg) |

---

## Integrated GitHub AI Video Skills (`skills/`)

All skills follow the open `SKILL.md` Agent Skills standard and are mirrored at `.claude/skills/` and `.agents/skills/` for instant discovery in **Antigravity, Claude Code, Codex, Cursor, Windsurf, and GitHub Copilot**.

### Custom Asian Mystery Craft Skills
- **`asian-mystery-director`** — Master end-to-end director chaining script → storyboard → voice → soundscape → Remotion render → QA.
- **`asian-mystery-storytelling`** — 5-beat documentary dread arc (135–145 WPM), cultural authenticity rules for China, India, Japan, Korea & Southeast Asia, and anti-cliché spoken rhythm.
- **`photorealistic-cinema-prompting`** — 6-layer 35mm Kodak documentary prompt bible (practical lighting only, visual continuity anchor cards, zero glossy CGI slop).
- **`horror-voice-and-soundscape`** — Narrator voice casting, broadcast warmth EQ/compression chain, 3-stem horror score + Foley beds, and `-14 LUFS` sidechain ducking.

### Top Upstream GitHub Video Skills Integrated
- From **[`remotion-dev/skills`](https://github.com/remotion-dev/skills)** (10.3k★): `remotion-best-practices`, `remotion-captions`, `remotion-render`
- From **[`digitalsamba/agent-video-toolkit`](https://github.com/digitalsamba/agent-video-toolkit)** (3.2k★): `video-design`, `elevenlabs`, `ltx2`
- From **[`iamaanahmad/agents-video-editing-skills`](https://github.com/iamaanahmad/agents-video-editing-skills)**: `motion-design-craft`, `audio-mixing`, `video-qa`

---

## Architecture & Pipeline

```
episodes/<slug>/episode.json
        │
        ├──► pipeline/visual_providers.py   (Local 35mm keyframes OR Fal FLUX/Kling OR Gemini Imagen/Veo)
        │
        ├──► pipeline/voice_engine.py       (Edge Neural TTS w/ exact WordBoundary timestamps
        │                                    OR Kokoro-82M offline OR ElevenLabs / OpenAI TTS
        │                                    + FFmpeg broadcast documentary voice mastering)
        │
        ├──► pipeline/soundscape_engine.py  (Procedural dark-ambient sub-bass drone + regional Foley
        │                                    + frame-accurate horror SFX + sidechain -14 LUFS mix)
        │
        ├──► pipeline/build_episode.py      ──► public/episodes/<slug>/timeline.json + subtitles.srt
        │
        ├──► Remotion (src/compositions/MysteryEpisode.tsx)
        │       • 6 calibrated 35mm camera motions + Perlin handheld breathing
        │       • Volumetric drifting mist, rain streaks, Himalayan snow, 35mm grain & gate flicker
        │       • Archival case headers, location/date chyrons & word-synced lower-third captions
        │       • Dynamic audio-anchored duration via calculateMetadata
        │
        └──► pipeline/qc_video.py           (Codec, EBU R128 loudness, black-frame & 3×3 contact sheet QA)
```

---

## Quick Start (Zero Paid API Keys Required)

### Prerequisites
- **Node.js 22+**
- **Python 3.10+** (`uv` recommended)
- **FFmpeg** (`sudo apt-get install ffmpeg` or `brew install ffmpeg`)

### 1. Install Dependencies
```bash
npm install
npx remotion browser ensure
uv sync
```

### 2. Build Audio, Soundscape & Timeline for an Episode
```bash
.venv/bin/python pipeline/build_episode.py episodes/01-beijing-bus-375/episode.json
```

### 3. Preview or Render 1080×1920 Cinema MP4
```bash
# Interactive Remotion Studio preview
npm run studio

# Render Episode 01 (China — Beijing Bus 375)
npm run render:ep1

# Render Episode 02 (India — Roopkund Skeleton Lake)
npm run render:ep2
```

### 4. Run Automated Broadcast QA & Contact Sheet
```bash
.venv/bin/python pipeline/qc_video.py episodes/01-beijing-bus-375/output.mp4
```

---

## Creating New Episodes

Browse [`stories/catalog.json`](stories/catalog.json) for 10 pre-researched mysteries across **China, India, Japan, and Southeast Asia** (including *Peng Jiamu in Lop Nur*, *The Night Kuldhara Vanished*, *The Fog of Jatinga*, *Bhangarh Fort*, *Fengmen Ghost Village*, *Old Inunaki Tunnel*, *Kongka La*, and *Biringan City*)—or ask your coding agent:

> *"Use the `asian-mystery-director` skill to create Episode 03 about the disappearance of Peng Jiamu in Lop Nur, China (1980)."*

### Upgrading Individual Stages with Pro API Keys (Optional)
Copy `.env.example` to `.env` and set any provider you want:
- **ElevenLabs** (`ELEVENLABS_API_KEY`) or **OpenAI TTS** (`OPENAI_API_KEY`) for premium voices
- **Fal.ai** (`FAL_KEY`) or **Google Gemini** (`GEMINI_API_KEY`) for automated FLUX.2 / Imagen stills or Kling / Veo full-motion clips (`python pipeline/visual_providers.py episodes/<slug>/episode.json --provider fal`)

---

## Repository Layout

```
├── AGENTS.md / CLAUDE.md          # Agent instructions & quality bar
├── skills/                        # 13 Open-standard SKILL.md craft & video skills
├── .claude/skills -> ../skills    # Claude Code auto-discovery
├── .agents/skills -> ../skills    # Antigravity / Codex / multi-agent discovery
├── pipeline/
│   ├── build_episode.py           # One-command audio + soundscape + timeline builder
│   ├── voice_engine.py            # Multi-provider neural TTS + word timings + broadcast EQ
│   ├── soundscape_engine.py       # Procedural horror drone + regional Foley + -14 LUFS mixer
│   ├── visual_providers.py        # Pluggable Local / Fal.ai / Gemini visual adapter
│   └── qc_video.py                # Automated loudness, stream, black-frame & contact-sheet QA
├── src/                           # Remotion 4 TypeScript cinema composition engine
├── stories/catalog.json           # 10 curated Asian mystery & uncanny folklore dossiers
└── episodes/
    ├── 01-beijing-bus-375/        # Finished China sample episode + MP4 + SRT + contact sheet
    └── 02-roopkund-skeleton-lake/ # Finished India sample episode + MP4 + SRT + contact sheet
```

## License & Attribution

MIT License — see [`LICENSE`](LICENSE) and [`NOTICE.md`](NOTICE.md) for attributions to integrated upstream open-source skills.

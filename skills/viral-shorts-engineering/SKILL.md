---
name: viral-shorts-engineering
description: Data-backed 2026 YouTube Shorts viral retention engineering skill for English and Hindi AI horror/mystery Shorts. Derived from 18,000-channel retention studies (AIR Media-Tech, Revid, Clipwise): 0s zero-dead-air hook, delayed payoff, 3-4.5s visual pattern interrupts, 38-46s seamless replay loops (>100% AVD), 2-3 word bold mobile/TV captions (English + Devanagari Hindi), and 30-50 char curiosity titles.
---

# Viral AI Horror & Mystery Shorts Engineering (2026 Playbook)

Based on 2026 YouTube Shorts algorithm mechanics (Stayed-to-Watch %, Average View Duration, Average Percentage Viewed > 100%, and Originality scoring), every viral Short in this studio obeys **7 non-negotiable retention laws**:

## 1. The 0.0-Second Zero-Dead-Air Hook (Stayed-to-Watch > 75%)
- **Speech starts at `60ms`** — zero slow fade-ins, zero silent title screens, zero "Hey guys".
- **Open on an impossible premise or belief-challenging question** that cannot be answered in 5 seconds (delay the payoff until the final 6 seconds!).
- **Immediate Visual + Audio Pattern Interrupt**: Frame 0 hits with a crisp **zoom-snap (`1.24x -> 1.08x`)** + deep **sub-bass impact (`sub_hit`)** + 2.2-second high-contrast hook stamp.

## 2. 3.0–4.5 Second Visual Pattern Interrupts
- Viewers swipe the moment a frame feels static for > 4.5 seconds.
- Structure every 40–46s Short into **8–10 tight visual beats** (each 3.5–5.0s long) alternating wide establishing shots, tense macro punch-ins, sudden dark-flash shock transitions (`shockCut: true`), and dynamic handheld camera motion.

## 3. 38–46 Second Sweet Spot + Seamless Replay Loop (> 100% AVD)
- **Never tack on a slow 3-second static outro card** — that causes a steep retention cliff right before replay!
- Instead, end on the chilling final twist at full momentum and cut cleanly with a **loop-bridge phrasing** that connects naturally back into the opening sentence so viewers replay the first 3–5 seconds automatically.

## 4. Mobile & Living-Room TV Bold Kinetic Captions (2–3 Words Max)
- Display **2–3 words at a time** in heavy bold (`54–58px`), positioned at the optical center-lower focal zone (`bottom: 24%`, safely above YouTube Shorts title/channel chrome and legible from a living-room TV!).
- Active spoken word pops slightly (`scale 1.07`) in high-contrast crimson/amber/ice accent with crisp drop shadow.
- **Hindi Devanagari Support**: Render Hindi captions in `Noto Sans Devanagari` (bold 700/800) with crisp line-height (`1.38`) so matras never clip.

## 5. Audio Pacing & Micro-Tension Spikes
- Keep speech brisk and gripping (`+2%` to `+6%` rate for Hindi `hi-IN-MadhurNeural`; `0.98–1.04` speed for English Kokoro `am_onyx` / `bm_george`).
- Layer a sonic punctuation cue (`sub_hit`, `riser_cut`, `heartbeat_pulse`, `hollow_bell`, `ice_crack`) every 6–9 seconds right on narrative turns.

## 6. 30–50 Character Curiosity Titles + Clean Metadata
- AIR 18,000-channel data: **30–50 character curiosity titles** outperform long titles on mobile Shorts feed & Browse.
- Include primary keyword once in title, twice naturally in description, spoken in the first 3 seconds, **3–5 tightly relevant hashtags**, `.srt` closed captions, and a debate-sparking **first comment**.

## 7. Multilingual Reach & Channel Discipline
- **English Shorts**: Global high-RPM mystery audience (US, UK, India, SE Asia, Australia).
- **Hindi Shorts**: Massive high-velocity Indian Shorts audience — use natural spoken Hindustani/Hindi (punchy, conversational, spine-chilling — never stiff textbook Hindi!).
- **Single-Language Discipline**: Do not mix Hindi and English long-term on the same brand-new channel; pick one primary language per channel so the YouTube Shorts seed audience matches 100% of your viewers, and stagger uploads (1–2/day at peak local hours) instead of dumping 6 videos in 1 minute.

## 8. Viral V2 Blueprint (Top-Grossing Faceless Horror/Mystery Format)
Engineered directly from the highest-grossing Shorts formats (Zack D. Films `85.4B` views, Mr. Nightmare, Fern, Bhoot FM, Horror Stories India, Khooni Kahaniyan) — enabled via `viralV2: true`:

1. **Raw Found-Footage / CCTV / Flashlight Realism** (never glossy "AI art"):
   - Shoot frames as gritty security camera footage, phone flashlight POV, or archival police evidence with real lens vignetting, subtle CRT scanlines, and natural shadows.
2. **Live Ticking CCTV HUD + Time-Place-Threat Hook (`0.0s`)**:
   - Frame 0 displays a live blinking red `REC · CAM-04` badge, ticking millisecond timecode (`03:12:04:18`), viewfinder corner brackets, and real location tag so the viewer's brain instantly registers real footage.
3. **Visual Anomaly Reticle Callout (`callout`)**:
   - On the climax reveal shot, drop a pulsing red targeting ring + `"LOOK HERE"` / `"यहाँ देखो"` label directly on the hidden silhouette/anomaly, followed by an immediate macro telephoto punch-in — forcing viewers to pause, squint, and replay (`>110%` AVD).
4. **1–2 Word Bouncing Hormozi-Horror Captions (No Box Clutter)**:
   - Heavy bold (`66–70px`) 1–2 word chunks with thick black stroke + hard drop shadow (no opaque dark pill covering the footage), Electric Yellow `#FFE042` on the active spoken word, and Blood Red `#FF3B30` on `dreadWords` (`scream`, `dead`, `blood`, `चीख`, `खून`, `मौत`, etc.).
5. **The `0.32s` Dead-Silence Drop Before the Twist (`silence_drop_boom`)**:
   - Cut the sub-bass drone completely silent for `0.32s` right before the twist word, then slam a sub-bass boom + riser (`whoosh_cut`, `cctv_static`, `accelerating_heartbeat`, `silence_drop_boom`).
6. **Optional True AI Video Diffusion Upgrade**:
   - Any scene in `episode.json` can swap seamlessly from animated photoreal stills to native AI video clips (`Kling` / `Wan 2.2` via `FAL_KEY` or `LTX-2`) via `videoSrc` in `CinematicShot.tsx`.


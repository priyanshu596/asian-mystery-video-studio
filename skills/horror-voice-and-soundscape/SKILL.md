---
name: horror-voice-and-soundscape
description: Voice direction, neural TTS mastering, and layered horror/mystery sound design skill. Use when choosing narrator voices, tuning speech cadence, generating dark ambient scores and environmental Foley cues, applying broadcast voice EQ/compression, and mixing narration + soundscape to -14 LUFS.
---

# Horror Voice Directing & Soundscape Design

In mystery and horror documentary video, **audio carries 60% of the realism and dread**. A flat robotic TTS voice over stock piano instantly kills immersion.

## 1. Narrator Voice Selection & Pacing

Match the voice timbre and regional accent to the story's documentary framing:

| Story Style | Free Neural Default (`edge-tts`) | Offline Local (`kokoro-onnx`) | Pro Upgrade (`elevenlabs`) |
|---|---|---|---|
| **Noir Urban Horror (China / East Asia)** | `en-US-AndrewMultilingualNeural` (`rate=-8%`, `pitch=-4Hz`) or `en-US-SteffanNeural` | `am_onyx` / `am_michael` | Deep documentary baritone (`stability=0.45`, `style=0.35`) |
| **Historical / Investigative Mystery (India / Himalayas)** | `en-GB-RyanNeural` (`rate=-7%`, `pitch=-3Hz`) or `en-IN-PrabhatNeural` | `bm_george` / `bm_daniel` | Weathered investigative narrator |
| **Intimate Folklore / Ghost Confessional** | `en-US-ChristopherNeural` (`rate=-10%`, `pitch=-5Hz`) | `bm_lewis` | Close-mic low-register storyteller |

## 2. Studio Voice Mastering Chain (FFmpeg)

Never drop raw TTS straight into the timeline. Always master voiceover with:
1. **Rumble cut**: `highpass=f=70`
2. **Close-mic documentary warmth**: `equalizer=f=135:t=q:w=1.2:g=2.8`
3. **Vocal presence & clarity**: `equalizer=f=3100:t=q:w=1.4:g=1.6`
4. **Gentle broadcast compression**: `acompressor=threshold=-20dB:ratio=3:attack=8:release=140:makeup=2`
5. **Micro room intimacy** (subtle dark studio tail without sounding cavernously fake).

## 3. Layered Horror Soundscape Architecture (3 Stems)

Build every episode's audio from three distinct stems mixed in `pipeline/build_soundscape.py`:
1. **Sub-Bass Tension Drone**: Slow-beating detuned low frequencies (38–58 Hz) + bowed dark harmonic fifths that gradually rise in intensity across Acts 1→4 and drop into sudden cold silence before the final beat.
2. **Environmental Bed (Place-Specific Realism)**:
   - *Urban China Night*: filtered wet-street rumble, distant hollow wind through concrete, faint intermittent rain hiss.
   - *Himalayan Glacier*: high-altitude howling ridge wind (bandpass-swept pink noise), subtle ice creak resonance.
   - *Desert Ruins (Rajasthan)*: dry night wind across stone, distant low tanpura-like drone harmonic.
3. **Punctuation SFX Cues (Frame-Accurate)**:
   - Low cinematic sub-boom (`sub_hit`) on title reveal & uncanny turn.
   - Distant metallic resonance / eerie chime (`metal_scrape`, `hollow_bell`) on archival clues.
   - Subtle muffled heartbeat pulse (`heartbeat_riser`) during the climax escalation.

## 4. Broadcast Loudness & Ducking Targets

- **Voiceover peak presence**: `-16` to `-14 LUFS` integrated.
- **Music/Soundscape bed under speech**: `-22 dB` to `-18 dB` below narration, automatically ducked using sidechain compression (`sidechaincompress`) whenever the narrator speaks, blooming subtly during the 0.6s–1.2s pauses between scenes.
- **Final Master**: Normalized to **`-14 LUFS`**, true peak **`<= -1.5 dBTP`**, stereo 48 kHz AAC 192 kbps.

---
name: asian-mystery-storytelling
description: Narrative craft and documentary scriptwriting skill for Asian mystery, horror, unsolved historical cases, and uncanny folklore from China, India, Japan, Korea, and Southeast Asia. Use when researching a case, structuring beats, writing narration scripts, or tuning hook-to-payoff pacing for short-form or long-form mystery documentaries.
---

# Asian Mystery & Uncanny Storytelling Craft

Write gripping, investigative, deeply respectful documentary horror and mystery scripts rooted in real Asian locations, folklore, and unsolved history. Never write generic creepypasta tropes ("little did they know", "a chilling scream echoed"). Earn dread through **specific dates, concrete geography, ordinary human witnesses, sensory realism, and quiet restraint**.

## 1. The 5-Beat Documentary Dread Arc (55–75 Seconds, 130–160 Words)

Every short-form episode follows five tightly paced beats timed to **135–145 words per minute** (leaving room for dramatic pauses and sonic swells):

| Beat | Timing | Purpose | Rule |
|---|---|---|---|
| **1. Cold Open Hook** | 0:00 – 0:07 | Drop directly into the impossible fact or uncanny detail. | Name a real year, place, or physical artifact in sentence one. No greetings, no "Welcome back". |
| **2. Real-World Anchor** | 0:07 – 0:20 | Ground the viewer in ordinary reality (the route, the weather, the witnesses). | Specific sensory anchors: sodium streetlights, monsoon fog, altitude in feet, old bus tickets, carved stone. |
| **3. The Uncanny Turn** | 0:20 – 0:38 | Introduce the anomaly that breaks natural expectation. | Show *behavior and physical evidence*, not adjectives ("they didn't cast shadows", "their feet never touched the floor", "every skull carried the exact same round fracture"). |
| **4. Escalation & Aftermath** | 0:38 – 0:54 | Reveal what happened next — official search, forensic discovery, or witness escape. | Contrast ordinary authorities (police logs, British rangers, DNA labs) with the inexplicable result. |
| **5. Lingering Question** | 0:54 – 1:05 | End on an unresolved chill that invites re-watching and discussion. | Leave one haunting image + one unanswered question. Never over-explain or wrap up neatly. |

## 2. Cultural & Regional Authenticity

- **China**: Ground in real geography and eras (1990s Beijing bus lines, Lop Nur salt crust, Qing-era funeral attire, Ming mountain villages, Hong Kong neon alleys). Distinguish clearly between documented historical mysteries (e.g., Peng Jiamu in Lop Nur, 1980) and famous urban legends/folklore (e.g., Beijing Bus 375, 1995).
- **India**: Anchor in exact states, topography, and history (Uttarakhand Himalayas at 16,500 ft, Kuldhara sandstone ruins in Jaisalmer, Bhangarh in Alwar, Jatinga Assam monsoon mist, Shaniwar Wada in Pune). Use authentic local terms lightly and naturally (e.g., *Paliwal Brahmins*, *Garhwal Himalayas*, *sadar*, *ghat*).
- **Broader Asia**: Japan (Aokigahara, Inunaki Tunnel, Kamikakushi), South Korea (Gonjiam, Jeju Haenyeo lore), Southeast Asia (Thailand Mae Nak, Indonesia Gunung Padang, Philippines Biringan City, Malaysia Highland Towers).

## 3. Spoken-Word Rhythm Rules (Anti-AI Narration Style)

- **Short, declarative sentences** mixed with one rhythmic longer line per beat. Average sentence length: 9–14 words.
- **Zero banned AI clichés**: Never use *delve, tapestry, chilling tale, spine-tingling, sends shivers down your spine, mysterious forces, little did they know, to this day nobody knows why* (replace with concrete facts: *"Eighty years later, no expedition has found who led them up that ridge."*).
- **Breath & Silence Markers**: Insert deliberate micro-pauses (`...` or separate scene boundaries) right *before* the reveal so the sub-bass riser and silence do half the scaring.
- **Visual-Audio Counterpoint**: Never narrate literally what the image already shows. If the frame shows a wet empty bus seat, narrate the temperature drop or the driver's silence.

## 4. Episode Manifest Output Format

Every story compiles into `episodes/<slug>/episode.json` containing:
- Metadata: `id`, `title`, `subtitle`, `region`, `country`, `year`, `coordinates`, `category` (`unsolved` | `uncanny_folklore` | `historical_horror`), `aspectRatio` (`9:16` or `16:9`).
- Voice profile: `provider`, `voice`, `rate`, `pitch`, `mood`.
- Audio atmosphere profile: `theme` (`urban_noir_china` | `himalayan_glacial` | `desert_ruins_india` | `monsoon_forest`), `bpm`, `tensionCurve`.
- `scenes[]`: 6–8 shots per episode, each with `id`, `beat`, `narration`, `imagePrompt`, `cameraMotion` (`slow_push_in`, `slow_pull_out`, `drift_left`, `drift_right`, `handheld_dread`, `vertigo_creeping`), `atmosphere` (`fog`, `rain`, `snow`, `dust`, `embers`), `sfxCue`, and `chyron` (optional archival date/location stamp).

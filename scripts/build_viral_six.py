#!/usr/bin/env python3
"""
Prepare all 6 viral-engineered Asian Mystery & Horror Shorts (3 English + 3 Hindi):
  - Cuts distinct wide / medium / macro / night-graded cinema shots per Short for rapid 4-6s visual pacing
  - Writes episode.json + viral social.json (30-50 char curiosity titles, hooks, first comments)
  - Builds mastered neural narration, regional horror soundscapes, SRT captions & 24fps timelines
"""

from __future__ import annotations

import glob
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance


REPO_ROOT = Path(__file__).resolve().parent.parent
ART_DIR = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c1d95f9c-ffd9-4817-b569-c6a0b4445ab7"
)


def _find_art(prefix: str) -> Path:
    matches = sorted(ART_DIR.glob(f"{prefix}_*.jpg"))
    if not matches:
        raise FileNotFoundError(f"Generated artifact not found for prefix: {prefix}")
    return matches[-1]


def _make_shot(
    src: Path,
    dst: Path,
    crop_box: tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0),
    rgb_scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
    contrast: float = 1.05,
    brightness: float = 1.0,
    mirror: bool = False,
) -> None:
    img = Image.open(src).convert("RGB")
    if mirror:
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    w, h = img.size
    x0, y0, x1, y1 = crop_box
    cropped = img.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1))).resize(
        (w, h), Image.Resampling.LANCZOS
    )
    arr = np.asarray(cropped, dtype=np.float32)
    arr[..., 0] *= rgb_scale[0]
    arr[..., 1] *= rgb_scale[1]
    arr[..., 2] *= rgb_scale[2]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if contrast != 1.0:
        out = ImageEnhance.Contrast(out).enhance(contrast)
    if brightness != 1.0:
        out = ImageEnhance.Brightness(out).enhance(brightness)
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst, quality=93)


def prepare_all_scenes() -> None:
    # 1. Kuldhara (EN)
    k_wide = _find_art("ep3_kuldhara_wide")
    k_court = _find_art("ep3_kuldhara_courtyard")
    d = REPO_ROOT / "public/episodes/03-en-kuldhara-curse/scenes"
    _make_shot(k_wide, d / "scene_01.jpg", (0.0, 0.0, 1.0, 1.0), (1.0, 0.98, 0.96), 1.08)
    _make_shot(k_court, d / "scene_02.jpg", (0.04, 0.22, 0.96, 0.98), (1.0, 0.96, 0.94), 1.12)
    _make_shot(k_wide, d / "scene_03.jpg", (0.14, 0.26, 0.86, 0.88), (0.86, 0.84, 0.95), 1.16, 0.92)
    _make_shot(k_court, d / "scene_04.jpg", (0.0, 0.02, 0.92, 0.72), (0.78, 0.82, 0.98), 1.20, 0.88)
    _make_shot(k_wide, d / "scene_05.jpg", (0.20, 0.34, 0.88, 0.92), (0.95, 0.78, 0.74), 1.22, 0.85)
    _make_shot(k_court, d / "scene_06.jpg", (0.16, 0.38, 0.90, 0.96), (0.80, 0.82, 0.94), 1.18, 0.90, mirror=True)
    _make_shot(k_wide, d / "scene_07.jpg", (0.06, 0.12, 0.94, 0.96), (0.65, 0.72, 0.92), 1.22, 0.86)

    # 2. Lop Nur / Peng Jiamu (EN)
    l_des = _find_art("ep4_lopnur_desert")
    l_note = _find_art("ep4_lopnur_note")
    d = REPO_ROOT / "public/episodes/04-en-lop-nur-peng-jiamu/scenes"
    _make_shot(l_des, d / "scene_01.jpg", (0.0, 0.0, 1.0, 1.0), (1.0, 0.97, 0.93), 1.08)
    _make_shot(l_note, d / "scene_02.jpg", (0.04, 0.18, 0.96, 0.94), (1.0, 0.96, 0.90), 1.10)
    _make_shot(l_des, d / "scene_03.jpg", (0.05, 0.32, 0.78, 0.92), (0.92, 0.88, 0.84), 1.16, 0.92)
    _make_shot(l_note, d / "scene_04.jpg", (0.28, 0.32, 0.96, 0.88), (0.96, 0.88, 0.80), 1.18, 0.92)
    _make_shot(l_des, d / "scene_05.jpg", (0.22, 0.18, 0.98, 0.84), (0.82, 0.86, 0.96), 1.20, 0.88)
    _make_shot(l_note, d / "scene_06.jpg", (0.02, 0.44, 0.76, 0.98), (0.88, 0.84, 0.82), 1.18, 0.90)
    _make_shot(l_des, d / "scene_07.jpg", (0.08, 0.08, 0.92, 0.86), (0.70, 0.76, 0.92), 1.22, 0.84)

    # 3. Inunaki Tunnel (EN)
    i_tun = _find_art("ep5_inunaki_tunnel")
    i_for = _find_art("ep5_inunaki_forest")
    d = REPO_ROOT / "public/episodes/05-en-inunaki-tunnel/scenes"
    _make_shot(i_tun, d / "scene_01.jpg", (0.0, 0.0, 1.0, 1.0), (0.96, 1.0, 0.98), 1.10)
    _make_shot(i_for, d / "scene_02.jpg", (0.0, 0.0, 1.0, 1.0), (0.96, 1.0, 0.98), 1.10)
    _make_shot(i_tun, d / "scene_03.jpg", (0.14, 0.28, 0.86, 0.84), (0.90, 0.98, 0.96), 1.18, 0.94)
    _make_shot(i_for, d / "scene_04.jpg", (0.12, 0.24, 0.92, 0.88), (0.86, 0.94, 1.0), 1.18, 0.92, mirror=True)
    _make_shot(i_tun, d / "scene_05.jpg", (0.20, 0.34, 0.80, 0.78), (1.02, 0.86, 0.84), 1.24, 0.88)
    _make_shot(i_for, d / "scene_06.jpg", (0.08, 0.14, 0.88, 0.78), (0.80, 0.88, 0.98), 1.20, 0.88)
    _make_shot(i_tun, d / "scene_07.jpg", (0.06, 0.14, 0.94, 0.92), (0.76, 0.84, 0.96), 1.22, 0.86)

    # 4. Bhangarh Fort (HI)
    b_gate = _find_art("ep6_bhangarh_gate")
    b_ruin = _find_art("ep6_bhangarh_ruins")
    d = REPO_ROOT / "public/episodes/06-hi-bhangarh-fort/scenes"
    _make_shot(b_gate, d / "scene_01.jpg", (0.0, 0.0, 1.0, 1.0), (1.02, 0.96, 0.92), 1.10)
    _make_shot(b_ruin, d / "scene_02.jpg", (0.0, 0.0, 1.0, 1.0), (0.96, 0.96, 1.0), 1.10)
    _make_shot(b_gate, d / "scene_03.jpg", (0.14, 0.24, 0.86, 0.88), (1.04, 0.86, 0.80), 1.18, 0.92)
    _make_shot(b_ruin, d / "scene_04.jpg", (0.02, 0.20, 0.78, 0.90), (0.84, 0.86, 1.0), 1.20, 0.88)
    _make_shot(b_ruin, d / "scene_05.jpg", (0.28, 0.24, 0.98, 0.84), (0.98, 0.82, 0.78), 1.22, 0.86)
    _make_shot(b_gate, d / "scene_06.jpg", (0.08, 0.10, 0.92, 0.82), (0.76, 0.82, 0.96), 1.22, 0.85)
    _make_shot(b_ruin, d / "scene_07.jpg", (0.10, 0.12, 0.90, 0.92), (0.72, 0.78, 0.94), 1.20, 0.86, mirror=True)

    # 5. Jatinga Valley (HI)
    j_fog = _find_art("ep7_jatinga_fog")
    j_brd = _find_art("ep7_jatinga_birds")
    d = REPO_ROOT / "public/episodes/07-hi-jatinga-valley/scenes"
    _make_shot(j_fog, d / "scene_01.jpg", (0.0, 0.0, 1.0, 1.0), (0.98, 1.0, 1.02), 1.10)
    _make_shot(j_brd, d / "scene_02.jpg", (0.0, 0.0, 1.0, 1.0), (0.96, 0.98, 1.02), 1.10)
    _make_shot(j_fog, d / "scene_03.jpg", (0.04, 0.28, 0.80, 0.92), (1.02, 0.94, 0.88), 1.18, 0.94)
    _make_shot(j_brd, d / "scene_04.jpg", (0.12, 0.22, 0.88, 0.86), (0.86, 0.92, 1.04), 1.20, 0.90)
    _make_shot(j_fog, d / "scene_05.jpg", (0.20, 0.12, 0.98, 0.80), (0.82, 0.90, 1.02), 1.22, 0.88, mirror=True)
    _make_shot(j_brd, d / "scene_06.jpg", (0.18, 0.34, 0.86, 0.90), (0.96, 0.86, 0.86), 1.22, 0.88)
    _make_shot(j_fog, d / "scene_07.jpg", (0.06, 0.14, 0.94, 0.94), (0.78, 0.86, 1.0), 1.20, 0.86)

    # 6. Fengmen Village (HI) — pairs misty village + macro doorway + compass anomaly detail
    f_vil = _find_art("ep8_fengmen_village")
    d = REPO_ROOT / "public/episodes/08-hi-fengmen-village/scenes"
    _make_shot(f_vil, d / "scene_01.jpg", (0.0, 0.0, 1.0, 1.0), (0.94, 0.98, 1.04), 1.10)
    _make_shot(f_vil, d / "scene_02.jpg", (0.02, 0.34, 0.72, 0.96), (0.88, 0.92, 1.02), 1.18, 0.90)
    _make_shot(l_note, d / "scene_03.jpg", (0.18, 0.26, 0.74, 0.74), (0.82, 0.88, 1.02), 1.22, 0.88)  # Brass compass macro!
    _make_shot(f_vil, d / "scene_04.jpg", (0.24, 0.22, 0.96, 0.86), (0.84, 0.90, 1.04), 1.20, 0.88)
    _make_shot(f_vil, d / "scene_05.jpg", (0.04, 0.44, 0.56, 0.94), (0.98, 0.82, 0.80), 1.26, 0.82)  # Dark doorway shock cut
    _make_shot(f_vil, d / "scene_06.jpg", (0.12, 0.08, 0.94, 0.76), (0.76, 0.84, 1.02), 1.20, 0.86, mirror=True)
    _make_shot(f_vil, d / "scene_07.jpg", (0.08, 0.16, 0.92, 0.94), (0.70, 0.78, 0.98), 1.24, 0.82)


EPISODES = [
    # ===================== 3 ENGLISH VIRAL SHORTS =====================
    {
        "episode": {
            "id": "ep03-en-kuldhara-curse",
            "slug": "03-en-kuldhara-curse",
            "language": "en",
            "viralMode": True,
            "hookBanner": "INDIA · 1825 · VANISHED OVERNIGHT",
            "title": "The Village That Emptied in One Night",
            "subtitle": "Kuldhara Ghost Village, Rajasthan",
            "country": "India",
            "region": "Jaisalmer · Rajasthan",
            "year": "1825",
            "coordinates": "26.86° N, 70.78° E",
            "category": "historical_horror",
            "caseStatus": "UNEXPLAINED",
            "closingQuestion": "Would you stay one night inside Kuldhara?",
            "accentColor": "#D95338",
            "aspectRatio": "9:16",
            "outroHoldMs": 220,
            "voice": {"provider": "kokoro", "kokoroVoice": "am_onyx", "kokoroSpeed": 1.02},
            "audio": {"theme": "desert_ruins_india"},
            "scenes": [
                {
                    "id": "scene_01", "beat": "hook", "chyron": "RAJASTHAN // 1825",
                    "narration": "Why did fifteen hundred people vanish from this Indian village in a single night, leaving warm food on their stoves?",
                    "cameraMotion": "punch_zoom", "atmosphere": "dust", "sfxCue": "sub_hit", "leadSilenceMs": 60, "tailSilenceMs": 140
                },
                {
                    "id": "scene_02", "beat": "anchor", "chyron": "KULDHARA // 84 VILLAGES",
                    "narration": "For five centuries, Kuldhara was one of the richest towns in Rajasthan. Then a ruthless minister gave them until sunrise to surrender the village chief's daughter.",
                    "cameraMotion": "drift_right", "atmosphere": "dust", "leadSilenceMs": 80, "tailSilenceMs": 160
                },
                {
                    "id": "scene_03", "beat": "turn", "chyron": "MIDNIGHT // SILENT EXODUS",
                    "narration": "When his soldiers rode in at dawn, every street was dead silent. Not a single resident remained across eighty-four neighboring villages.",
                    "cameraMotion": "handheld_dread", "atmosphere": "fog", "sfxCue": "riser_cut", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 180
                },
                {
                    "id": "scene_04", "beat": "clue", "chyron": "NO FOOTPRINTS // NO WITNESSES",
                    "narration": "Nobody ever saw where they went. No caravan was spotted in the desert, and no neighboring kingdom recorded them arriving.",
                    "cameraMotion": "vertigo_creeping", "atmosphere": "fog", "leadSilenceMs": 80, "tailSilenceMs": 160
                },
                {
                    "id": "scene_05", "beat": "curse", "chyron": "THE FINAL CURSE",
                    "narration": "Before disappearing, the elders cursed the sandstone ruins so no human could ever settle there again.",
                    "cameraMotion": "whip_pan_left", "atmosphere": "dust", "sfxCue": "heartbeat_pulse", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 160
                },
                {
                    "id": "scene_06", "beat": "modern_proof", "chyron": "2013 // PARANORMAL STUDY",
                    "narration": "Two hundred years later, guards still lock the gates before sunset after overnight teams found handprints on locked cars and shadows moving across empty roofs.",
                    "cameraMotion": "slow_push_in", "atmosphere": "fog", "sfxCue": "hollow_bell", "leadSilenceMs": 80, "tailSilenceMs": 160
                },
                {
                    "id": "scene_07", "beat": "loop_payoff", "chyron": "STATUS // ABANDONED",
                    "narration": "And every traveler who hears the desert wind here asks the exact same question...",
                    "cameraMotion": "slow_pull_out", "atmosphere": "dust", "sfxCue": "final_sting", "leadSilenceMs": 80, "tailSilenceMs": 140
                },
            ],
        },
        "social": {
            "youtubeTitle": "1,500 People Vanished in One Night #Shorts",
            "youtubeDescription": "In 1825, 1,500 residents of Kuldhara Ghost Village in Rajasthan, India vanished overnight — leaving behind a curse that keeps the ruins abandoned 200 years later.\n\nWhy did 84 Rajasthani villages empty without a single witness? Comment your theory below.\n\n#Shorts #Kuldhara #IndiaMystery #UnsolvedMystery #AsianHorror",
            "youtubeFirstComment": "200 years later and still nobody lives in Kuldhara after sunset. Would you dare spend one night inside these ruins? 👇",
            "instagramCaption": "1,500 people vanished overnight — and left dinner warm on the fire. 🏜️🕯️\n\nKuldhara, Rajasthan (1825). Not a single witness ever saw where 84 villages went.\n\n#kuldhara #indiamystery #unsolvedmystery #asianhorror #scarystories #reels",
            "instagramFirstComment": "Would you survive one night inside Kuldhara after sunset? 👇",
            "coverScene": "scene_01",
            "tags": ["Kuldhara", "Kuldhara ghost village", "India mystery", "Rajasthan horror", "unsolved mystery India", "Asian horror", "scary shorts", "Shorts"],
            "youtubeCategoryId": "24",
            "youtubePrivacy": "public",
        },
    },
    {
        "episode": {
            "id": "ep04-en-lop-nur-peng-jiamu",
            "slug": "04-en-lop-nur-peng-jiamu",
            "language": "en",
            "viralMode": True,
            "hookBanner": "CHINA · 1980 · TOP-SECRET DESERT",
            "title": "China's Deadest Desert Swallowed a Genius",
            "subtitle": "The Vanishing of Peng Jiamu",
            "country": "China",
            "region": "Lop Nur · Xinjiang",
            "year": "1980",
            "coordinates": "40.50° N, 90.50° E",
            "category": "unsolved",
            "caseStatus": "UNSOLVED",
            "closingQuestion": "What really happened to Peng Jiamu in Lop Nur?",
            "accentColor": "#C83E2B",
            "aspectRatio": "9:16",
            "outroHoldMs": 220,
            "voice": {"provider": "kokoro", "kokoroVoice": "bm_george", "kokoroSpeed": 1.02},
            "audio": {"theme": "desert_ruins_india"},
            "scenes": [
                {
                    "id": "scene_01", "beat": "hook", "chyron": "LOP NUR, CHINA // JUNE 17, 1980",
                    "narration": "How did China's most famous scientist vanish without a single footprint in the flattest desert on Earth?",
                    "cameraMotion": "punch_zoom", "atmosphere": "dust", "sfxCue": "sub_hit", "leadSilenceMs": 60, "tailSilenceMs": 140
                },
                {
                    "id": "scene_02", "beat": "anchor", "chyron": "PENG JIAMU // EXPEDITION LEADER",
                    "narration": "In June 1980, biochemist Peng Jiamu led an expedition deep into Lop Nur—the dried nuclear test basin locals call the Sea of Death.",
                    "cameraMotion": "drift_left", "atmosphere": "dust", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_03", "beat": "turn", "chyron": "WATER & FUEL CRITICALLY LOW",
                    "narration": "When their fuel and water nearly ran out, Peng refused to pay for an expensive military helicopter rescue.",
                    "cameraMotion": "handheld_dread", "atmosphere": "dust", "sfxCue": "riser_cut", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_04", "beat": "note", "chyron": "THE LAST HANDWRITTEN NOTE",
                    "narration": "The next morning, his team found his jeep empty—and one handwritten line on his map: I have gone east to find water.",
                    "cameraMotion": "vertigo_creeping", "atmosphere": "dust", "sfxCue": "sub_hit", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 160
                },
                {
                    "id": "scene_05", "beat": "search", "chyron": "4 MASSIVE MILITARY SEARCHES",
                    "narration": "China launched one of the largest manhunts in history. Dozens of aircraft, helicopters, and over a thousand soldiers combed every mile of salt crust.",
                    "cameraMotion": "whip_pan_right", "atmosphere": "fog", "sfxCue": "heartbeat_pulse", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_06", "beat": "payoff", "chyron": "46 YEARS // ZERO TRACE",
                    "narration": "They found six mummified bodies over the next thirty years—and DNA proved none of them were Peng Jiamu.",
                    "cameraMotion": "slow_push_in", "atmosphere": "dust", "sfxCue": "hollow_bell", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 160
                },
                {
                    "id": "scene_07", "beat": "loop_payoff", "chyron": "STATUS // NEVER FOUND",
                    "narration": "Even today, every expedition into Xinjiang still cannot explain...",
                    "cameraMotion": "slow_pull_out", "atmosphere": "dust", "sfxCue": "final_sting", "leadSilenceMs": 80, "tailSilenceMs": 140
                },
            ],
        },
        "social": {
            "youtubeTitle": "China's Desert Swallowed a Genius #Shorts",
            "youtubeDescription": "In June 1980, famous Chinese scientist Peng Jiamu left a 7-word note in the Lop Nur desert and vanished without a trace. Four massive military searches and 46 years later, he has never been found.\n\nWhat do you think happened in Lop Nur? Comment below.\n\n#Shorts #LopNur #PengJiamu #ChinaMystery #UnsolvedMystery",
            "youtubeFirstComment": "60 aircraft, 1,000+ soldiers, and 6 wrong mummies found later — how does someone disappear on flat salt crust? Drop your theory 👇",
            "instagramCaption": "He left a 7-word note in China's deadest desert — and vanished forever. 🧭🏜️\n\nLop Nur, Xinjiang (1980). 46 years later, Peng Jiamu has still never been found.\n\n#lopnur #chinamystery #unsolvedmystery #asianmystery #truecrime #reels",
            "instagramFirstComment": "What really happened to Peng Jiamu in Lop Nur? 👇",
            "coverScene": "scene_04",
            "tags": ["Peng Jiamu", "Lop Nur mystery", "China unsolved mystery", "Xinjiang desert", "Asian mystery", "unsolved disappearance", "Shorts"],
            "youtubeCategoryId": "27",
            "youtubePrivacy": "public",
        },
    },
    {
        "episode": {
            "id": "ep05-en-inunaki-tunnel",
            "slug": "05-en-inunaki-tunnel",
            "language": "en",
            "viralMode": True,
            "hookBanner": "JAPAN · SEALED WITH CONCRETE",
            "title": "Why Japan Sealed This Tunnel Forever",
            "subtitle": "The Old Inunaki Tunnel, Fukuoka",
            "country": "Japan",
            "region": "Miyawaka · Fukuoka",
            "year": "1988",
            "coordinates": "33.69° N, 130.56° E",
            "category": "uncanny_folklore",
            "caseStatus": "RESTRICTED",
            "closingQuestion": "Why won't locals drive past Old Inunaki after dark?",
            "accentColor": "#D93829",
            "aspectRatio": "9:16",
            "outroHoldMs": 220,
            "voice": {"provider": "kokoro", "kokoroVoice": "am_onyx", "kokoroSpeed": 1.02},
            "audio": {"theme": "urban_noir_china"},
            "scenes": [
                {
                    "id": "scene_01", "beat": "hook", "chyron": "FUKUOKA, JAPAN // OLD INUNAKI",
                    "narration": "Why did the Japanese government wall off this mountain tunnel with giant concrete blocks—and ban anyone from going near it?",
                    "cameraMotion": "punch_zoom", "atmosphere": "fog", "sfxCue": "sub_hit", "leadSilenceMs": 60, "tailSilenceMs": 140
                },
                {
                    "id": "scene_02", "beat": "anchor", "chyron": "BUILT 1949 // ABANDONED 1975",
                    "narration": "Carved through freezing cedar mountains in 1949, Old Inunaki Tunnel was abandoned after a wider highway opened nearby.",
                    "cameraMotion": "drift_right", "atmosphere": "rain", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_03", "beat": "turn", "chyron": "DECEMBER 1988 // TRUE CRIME",
                    "narration": "Then in December 1988, a brutal murder inside the dark tunnel turned the mountain road into Japan's most feared location.",
                    "cameraMotion": "handheld_dread", "atmosphere": "fog", "sfxCue": "riser_cut", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_04", "beat": "legend", "chyron": "THE ERASED VILLAGE",
                    "narration": "Soon, hikers began reporting static-filled phone calls, car engines dying at the entrance, and rumors of a hidden village erased from Japanese maps.",
                    "cameraMotion": "vertigo_creeping", "atmosphere": "fog", "sfxCue": "heartbeat_pulse", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_05", "beat": "barrier", "chyron": "SEALED PERMANENTLY",
                    "narration": "To stop trespassers from disappearing into the pitch-black shaft, officials stacked massive concrete blocks across both mouths of the tunnel.",
                    "cameraMotion": "whip_pan_left", "atmosphere": "fog", "sfxCue": "sub_hit", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_06", "beat": "payoff", "chyron": "STILL WATCHED AT NIGHT",
                    "narration": "Yet visitors who hike past the rusted guardrails after midnight still claim they hear footsteps echoing from behind the solid concrete wall.",
                    "cameraMotion": "slow_push_in", "atmosphere": "rain", "sfxCue": "hollow_bell", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_07", "beat": "loop_payoff", "chyron": "ACCESS // FORBIDDEN",
                    "narration": "And anyone who shines a flashlight on those mossy blocks immediately wonders...",
                    "cameraMotion": "slow_pull_out", "atmosphere": "fog", "sfxCue": "final_sting", "leadSilenceMs": 80, "tailSilenceMs": 140
                },
            ],
        },
        "social": {
            "youtubeTitle": "Why Japan Sealed This Tunnel #Shorts",
            "youtubeDescription": "Deep in Fukuoka's misty mountains sits Old Inunaki Tunnel — walled shut with massive concrete blocks after a real 1988 tragedy and decades of eerie encounters.\n\nWould you walk up to that concrete barrier at midnight? Comment below.\n\n#Shorts #InunakiTunnel #JapanHorror #AsianMystery #CreepyStories",
            "youtubeFirstComment": "The real 1988 history behind Old Inunaki is even darker than the urban legend. Would you hike up to that concrete wall at 2 AM? 👇",
            "instagramCaption": "Japan stacked massive concrete blocks to seal this tunnel forever. 🔦🌲\n\nOld Inunaki Tunnel, Fukuoka. Even today, hikers claim they hear footsteps from behind the sealed wall.\n\n#inunakitunnel #japanhorror #asianmystery #scarystories #urbanlegend #reels",
            "instagramFirstComment": "Would you walk up to Old Inunaki Tunnel at midnight? 👇",
            "coverScene": "scene_01",
            "tags": ["Inunaki Tunnel", "Old Inunaki Tunnel", "Japan horror", "Japanese urban legend", "Asian horror", "scary tunnel", "Shorts"],
            "youtubeCategoryId": "24",
            "youtubePrivacy": "public",
        },
    },

    # ===================== 3 HINDI VIRAL SHORTS =====================
    {
        "episode": {
            "id": "ep06-hi-bhangarh-fort",
            "slug": "06-hi-bhangarh-fort",
            "language": "hi",
            "viralMode": True,
            "hookBanner": "भारत · सूर्यास्त के बाद प्रवेश वर्जित",
            "title": "भानगढ़ किले में रात को जाना गैर-कानूनी क्यों है?",
            "subtitle": "भानगढ़ किला, अलवर, राजस्थान",
            "country": "India",
            "region": "Alwar · Rajasthan",
            "year": "1631",
            "coordinates": "27.10° N, 76.29° E",
            "category": "uncanny_folklore",
            "caseStatus": "RESTRICTED",
            "closingQuestion": "क्या आप सूरज डूबने के बाद भानगढ़ में रुकेंगे?",
            "accentColor": "#D93829",
            "aspectRatio": "9:16",
            "outroHoldMs": 220,
            "voice": {"provider": "edge", "voice": "hi-IN-MadhurNeural", "rate": "+5%", "pitch": "-2Hz"},
            "audio": {"theme": "desert_ruins_india"},
            "scenes": [
                {
                    "id": "scene_01", "beat": "hook", "chyron": "भानगढ़ किला // राजस्थान",
                    "narration": "सूरज डूबते ही भारत के इस किले में किसी को भी रुकने की कानूनी इजाज़त क्यों नहीं है?",
                    "cameraMotion": "punch_zoom", "atmosphere": "dust", "sfxCue": "sub_hit", "leadSilenceMs": 60, "tailSilenceMs": 140
                },
                {
                    "id": "scene_02", "beat": "anchor", "chyron": "ASI का आधिकारिक चेतावनी बोर्ड",
                    "narration": "राजस्थान के अलवर में मौजूद भानगढ़ किले के गेट पर खुद भारत सरकार का बोर्ड लगा है—सूर्यास्त के बाद अंदर जाना सख्त मना है।",
                    "cameraMotion": "drift_right", "atmosphere": "dust", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_03", "beat": "turn", "chyron": "1631 // एक रात में उजड़ा शहर",
                    "narration": "सोलहवीं सदी में यहाँ दस हज़ार से ज़्यादा लोग रहते थे, लेकिन कहते हैं एक तांत्रिक के श्राप के बाद पूरा किला रातों-रात खाली हो गया।",
                    "cameraMotion": "handheld_dread", "atmosphere": "fog", "sfxCue": "riser_cut", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_04", "beat": "anomaly", "chyron": "बिना छत के खंडहर",
                    "narration": "आज भी भानगढ़ के किसी भी घर पर छत नहीं टिकती। स्थानीय लोगों का दावा है कि जब भी छत बनाई गई, वह अपने आप गिर गई।",
                    "cameraMotion": "vertigo_creeping", "atmosphere": "fog", "sfxCue": "heartbeat_pulse", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_05", "beat": "encounters", "chyron": "रात के रहस्यमयी अनुभव",
                    "narration": "रात में आसपास से गुज़रने वालों ने इन खाली महलों से पायल की आवाज़ें और किसी के पीछा करने का एहसास बताया है।",
                    "cameraMotion": "whip_pan_left", "atmosphere": "fog", "sfxCue": "sub_hit", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_06", "beat": "payoff", "chyron": "शाम 6 बजे ताले बंद",
                    "narration": "इसीलिए शाम ढलते ही सुरक्षा गार्ड सबको बाहर निकालकर किले के बड़े दरवाज़े बंद कर देते हैं।",
                    "cameraMotion": "slow_push_in", "atmosphere": "dust", "sfxCue": "hollow_bell", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_07", "beat": "loop_payoff", "chyron": "सवाल आज भी अनसुलझा",
                    "narration": "और हर मुसाफिर इन अंधेरे दरवाज़ों को देखकर यही सोचता है कि...",
                    "cameraMotion": "slow_pull_out", "atmosphere": "dust", "sfxCue": "final_sting", "leadSilenceMs": 80, "tailSilenceMs": 140
                },
            ],
        },
        "social": {
            "youtubeTitle": "भानगढ़ किले में रात को जाना मना क्यों है? #Shorts",
            "youtubeDescription": "राजस्थान के अलवर में स्थित भानगढ़ किला भारत की सबसे डरावनी और रहस्यमयी जगहों में से एक है, जहाँ सूर्यास्त के बाद प्रवेश पर ASI की आधिकारिक रोक है।\n\nक्या आप कभी भानगढ़ गए हैं या जाना चाहेंगे? कमेंट में बताएं!\n\n#Shorts #BhangarhFort #HindiHorror #IndianMystery #ScaryFacts",
            "youtubeFirstComment": "अगर आपको 1 लाख रुपये मिलें, तो क्या आप सूर्यास्त के बाद भानगढ़ किले के अंदर एक रात रुकेंगे? कमेंट में बताओ 👇",
            "instagramCaption": "सूरज डूबते ही भारत के इस किले के दरवाज़े ताले में बंद हो जाते हैं। 🏰🌑\n\nभानगढ़ किला, राजस्थान — क्या ये सिर्फ़ लोककथा है या कुछ और?\n\n#bhangarh #hindihorror #indianmystery #scaryreels #rajasthan #reels",
            "instagramFirstComment": "क्या आप रात में भानगढ़ किले के अंदर जाने की हिम्मत करेंगे? 👇",
            "coverScene": "scene_01",
            "tags": ["Bhangarh Fort", "Bhangarh Fort horror", "Hindi horror shorts", "scary story Hindi", "India haunted places", "Rajasthan mystery", "Shorts"],
            "youtubeCategoryId": "24",
            "youtubePrivacy": "public",
        },
    },
    {
        "episode": {
            "id": "ep07-hi-jatinga-valley",
            "slug": "07-hi-jatinga-valley",
            "language": "hi",
            "viralMode": True,
            "hookBanner": "असम · अमावस्या की रहस्यमयी रातें",
            "title": "असम की इस घाटी में पक्षी आसमान से क्यों गिरते हैं?",
            "subtitle": "जतिंगा घाटी, दीमा हसाओ, असम",
            "country": "India",
            "region": "Dima Hasao · Assam",
            "year": "1905–2026",
            "coordinates": "25.13° N, 93.03° E",
            "category": "unsolved",
            "caseStatus": "UNSOLVED",
            "closingQuestion": "जतिंगा की धुंध में आखिर ऐसा क्या है?",
            "accentColor": "#4EA3C8",
            "aspectRatio": "9:16",
            "outroHoldMs": 220,
            "voice": {"provider": "edge", "voice": "hi-IN-MadhurNeural", "rate": "+5%", "pitch": "-2Hz"},
            "audio": {"theme": "monsoon_forest"},
            "scenes": [
                {
                    "id": "scene_01", "beat": "hook", "chyron": "जतिंगा // असम, भारत",
                    "narration": "असम की इस शांत पहाड़ी घाटी में हर साल अमावस्या की रात सैकड़ों पक्षी अचानक आसमान से क्यों गिरने लगते हैं?",
                    "cameraMotion": "punch_zoom", "atmosphere": "fog", "sfxCue": "sub_hit", "leadSilenceMs": 60, "tailSilenceMs": 140
                },
                {
                    "id": "scene_02", "beat": "anchor", "chyron": "सितंबर से नवंबर // शाम 7 से 10",
                    "narration": "यह अजीब घटना सिर्फ़ सितंबर से नवंबर के बीच, घने कोहरे वाली बिना चाँद की रातों में, शाम सात से दस बजे के बीच होती है।",
                    "cameraMotion": "drift_left", "atmosphere": "rain", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_03", "beat": "turn", "chyron": "केवल 1.5 किलोमीटर की पट्टी",
                    "narration": "सबसे हैरान करने वाली बात यह है कि ये घटना पूरे पहाड़ पर नहीं, बल्कि सिर्फ़ डेढ़ किलोमीटर लंबी एक खास पट्टी में ही होती है।",
                    "cameraMotion": "handheld_dread", "atmosphere": "fog", "sfxCue": "riser_cut", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_04", "beat": "sighting", "chyron": "40 से ज़्यादा प्रजातियाँ",
                    "narration": "घने कोहरे से निकलकर चालीस से ज़्यादा प्रजातियों के पक्षी गाँव की रोशनी की तरफ़ खिंचे चले आते हैं—जैसे उनकी दिशा खो गई हो।",
                    "cameraMotion": "vertigo_creeping", "atmosphere": "fog", "sfxCue": "heartbeat_pulse", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_05", "beat": "science", "chyron": "वैज्ञानिक आज भी हैरान",
                    "narration": "वैज्ञानिक मानते हैं कि तेज़ पहाड़ी हवा, घना कोहरा और चुंबकीय बदलाव पक्षियों को भटका देते हैं।",
                    "cameraMotion": "whip_pan_right", "atmosphere": "rain", "sfxCue": "sub_hit", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_06", "beat": "payoff", "chyron": "120 साल पुराना रहस्य",
                    "narration": "लेकिन एक सौ बीस साल बाद भी कोई नहीं जानता कि पक्षी हर साल ठीक उसी एक जगह पर वापस क्यों आते हैं।",
                    "cameraMotion": "slow_push_in", "atmosphere": "fog", "sfxCue": "hollow_bell", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_07", "beat": "loop_payoff", "chyron": "स्थिति // अनसुलझा",
                    "narration": "और हर मानसून के बाद जतिंगा के लोग फिर वही सवाल पूछते हैं कि...",
                    "cameraMotion": "slow_pull_out", "atmosphere": "fog", "sfxCue": "final_sting", "leadSilenceMs": 80, "tailSilenceMs": 140
                },
            ],
        },
        "social": {
            "youtubeTitle": "असम के जतिंगा में पक्षी क्यों गिरते हैं? #Shorts",
            "youtubeDescription": "असम के दीमा हसाओ ज़िले की जतिंगा घाटी भारत के सबसे अनसुलझे रहस्यों में से एक है। हर साल अमावस्या की कोहरे भरी रातों में सैकड़ों पक्षी सिर्फ़ 1.5 किमी की एक खास पट्टी में आसमान से नीचे आ गिरते हैं।\n\nआपको क्या लगता है इसकी असली वजह क्या है? कमेंट में बताएं।\n\n#Shorts #Jatinga #AssamMystery #HindiMystery #UnsolvedIndia",
            "youtubeFirstComment": "120 साल बाद भी विज्ञान इसका पूरा जवाब नहीं ढूंढ पाया — आपको क्या लगता है जतिंगा की इस 1.5 किमी पट्टी में ऐसा क्या है? 👇",
            "instagramCaption": "120 साल पुराना रहस्य जिसे आज तक विज्ञान पूरा नहीं सुलझा पाया। 🌫️🕯️\n\nजतिंगा, असम — सिर्फ़ अमावस्या की कोहरे भरी रातों में ही ऐसा क्यों होता है?\n\n#jatinga #assammystery #hindimystery #unsolvedindia #horrorreels #reels",
            "instagramFirstComment": "क्या आपने पहले जतिंगा घाटी के बारे में सुना था? कमेंट में बताओ 👇",
            "coverScene": "scene_01",
            "tags": ["Jatinga mystery", "Jatinga Assam", "Hindi mystery shorts", "unsolved mystery India", "scary facts Hindi", "Assam birds mystery", "Shorts"],
            "youtubeCategoryId": "27",
            "youtubePrivacy": "public",
        },
    },
    {
        "episode": {
            "id": "ep08-hi-fengmen-village",
            "slug": "08-hi-fengmen-village",
            "language": "hi",
            "viralMode": True,
            "hookBanner": "चीन · 'भूतों का दरवाज़ा' गाँव",
            "title": "चीन का वो गाँव जहाँ कम्पास घूमने लगते हैं",
            "subtitle": "फेंगमेन घोस्ट विलेज, हेनान, चीन",
            "country": "China",
            "region": "Taihang Mountains · Henan",
            "year": "1981",
            "coordinates": "35.15° N, 112.91° E",
            "category": "uncanny_folklore",
            "caseStatus": "ABANDONED",
            "closingQuestion": "क्या आप फेंगमेन की उस खाली कुर्सी पर बैठेंगे?",
            "accentColor": "#C83E2B",
            "aspectRatio": "9:16",
            "outroHoldMs": 220,
            "voice": {"provider": "edge", "voice": "hi-IN-MadhurNeural", "rate": "+5%", "pitch": "-2Hz"},
            "audio": {"theme": "urban_noir_china"},
            "scenes": [
                {
                    "id": "scene_01", "beat": "hook", "chyron": "फेंगमेन गाँव // हेनान, चीन",
                    "narration": "चीन के पहाड़ों में छिपे इस वीरान गाँव में कदम रखते ही हर कम्पास की सुई पागलों की तरह क्यों घूमने लगती है?",
                    "cameraMotion": "punch_zoom", "atmosphere": "fog", "sfxCue": "sub_hit", "leadSilenceMs": 60, "tailSilenceMs": 140
                },
                {
                    "id": "scene_02", "beat": "anchor", "chyron": "फेंगमेन // भूतों का द्वार",
                    "narration": "ताइहांग की घनी घाटियों में बसे इस गाँव का नाम है फेंगमेन—जिसे लोग चीन का सबसे डरावना घोस्ट विलेज कहते हैं।",
                    "cameraMotion": "drift_right", "atmosphere": "fog", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_03", "beat": "anomaly", "chyron": "कम्पास और GPS फेल",
                    "narration": "1981 में यहाँ के आखिरी परिवार भी अचानक गाँव छोड़कर चले गए। आज यहाँ घुसते ही फोन सिग्नल और कम्पास काम करना बंद कर देते हैं।",
                    "cameraMotion": "handheld_dread", "atmosphere": "fog", "sfxCue": "riser_cut", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_04", "beat": "architecture", "chyron": "प्राचीन फेंगशुई के खिलाफ",
                    "narration": "गाँव का हर पत्थर का घर प्राचीन चीनी फेंगशुई के नियम तोड़कर उत्तर दिशा की ओर बनाया गया था।",
                    "cameraMotion": "vertigo_creeping", "atmosphere": "fog", "sfxCue": "heartbeat_pulse", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_05", "beat": "chair", "chyron": "खाली घर की रहस्यमयी कुर्सी",
                    "narration": "सालों तक एक सुनसान घर के बीचों-बीच एक अकेली पुरानी लकड़ी की कुर्सी रखी थी—कहते हैं जो उस पर बैठा, वह बीमार पड़ गया।",
                    "cameraMotion": "whip_pan_left", "atmosphere": "dust", "sfxCue": "sub_hit", "shockCut": True, "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_06", "beat": "payoff", "chyron": "45 साल से पूरी तरह वीरान",
                    "narration": "2002 में एक ट्रैकिंग टीम ने यहाँ रात बिताई और सुबह होने से पहले ही अजीब आवाज़ों से डरकर पहाड़ से भाग निकली।",
                    "cameraMotion": "slow_push_in", "atmosphere": "fog", "sfxCue": "hollow_bell", "leadSilenceMs": 80, "tailSilenceMs": 150
                },
                {
                    "id": "scene_07", "beat": "loop_payoff", "chyron": "चीन का सबसे रहस्यमयी गाँव",
                    "narration": "और आज भी कोई नहीं समझा पाया कि...",
                    "cameraMotion": "slow_pull_out", "atmosphere": "fog", "sfxCue": "final_sting", "leadSilenceMs": 80, "tailSilenceMs": 140
                },
            ],
        },
        "social": {
            "youtubeTitle": "चीन का शापित गाँव जहाँ कम्पास फेल हो जाते हैं #Shorts",
            "youtubeDescription": "चीन के हेनान प्रांत के ताइहांग पहाड़ों में छिपा फेंगमेन गाँव (Fengmen Ghost Village) 1981 से पूरी तरह वीरान पड़ा है। यहाँ कम्पास और GPS काम करना बंद कर देते हैं और हर घर प्राचीन फेंगशुई नियम के खिलाफ बना है।\n\nक्या आप इस वीरान गाँव में रात बिताएंगे? कमेंट में बताएं।\n\n#Shorts #FengmenVillage #ChinaMystery #HindiHorror #AsianHorror",
            "youtubeFirstComment": "1981 से पूरा गाँव खाली पड़ा है और अंदर घुसते ही कम्पास घूमने लगता है — आपकी क्या थ्योरी है? कमेंट में बताओ 👇",
            "instagramCaption": "चीन का वो पहाड़ी गाँव जहाँ कदम रखते ही कम्पास घूमने लगते हैं। 🧭🌫️\n\nफेंगमेन घोस्ट विलेज, हेनान — 1981 से आज तक पूरी तरह वीरान।\n\n#fengmenvillage #chinamystery #hindihorror #asianhorror #scarystories #reels",
            "instagramFirstComment": "क्या आप फेंगमेन गाँव में एक रात बिताने की हिम्मत करेंगे? 👇",
            "coverScene": "scene_01",
            "tags": ["Fengmen Village", "China ghost village", "Hindi horror shorts", "China mystery Hindi", "scary places Asia", "unsolved mystery Hindi", "Shorts"],
            "youtubeCategoryId": "24",
            "youtubePrivacy": "public",
        },
    },
]


def main() -> None:
    print("[1/3] Preparing 42 cinema scene cuts across 6 viral Shorts...")
    prepare_all_scenes()

    print("[2/3] Writing episode.json and viral social.json manifests...")
    ep_paths: list[Path] = []
    for item in EPISODES:
        ep = item["episode"]
        social = item["social"]
        ep_dir = REPO_ROOT / "episodes" / ep["slug"]
        ep_dir.mkdir(parents=True, exist_ok=True)
        ep_json = ep_dir / "episode.json"
        ep_json.write_text(json.dumps(ep, indent=2, ensure_ascii=False), encoding="utf-8")
        (ep_dir / "social.json").write_text(json.dumps(social, indent=2, ensure_ascii=False), encoding="utf-8")
        ep_paths.append(ep_json)

    print("[3/3] Synthesizing narration, horror soundscapes & 24fps viral timelines...")
    py = str(REPO_ROOT / ".venv" / "bin" / "python")
    for ep_json in ep_paths:
        print(f"  -> Building {ep_json.parent.name}...")
        subprocess.run([py, str(REPO_ROOT / "pipeline" / "build_episode.py"), str(ep_json)], check=True)

    print("\nALL 6 VIRAL EPISODES BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()

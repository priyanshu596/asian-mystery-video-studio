#!/usr/bin/env python3
"""
Build & Render the 2 Viral V2 Flagship Shorts (bit-for-bit 10M+ view Shorts blueprint):
  - 09-v2-hi-shaniwar-wada      (Hindi · Shaniwar Wada, Pune · CCTV + Flashlight Found Footage)
  - 10-v2-en-beijing-ghost-subway (English · Beijing Subway Ghost Station 101 · CCTV + Found Footage)

Viral V2 Engineering:
  - 34-38s hyper-tight length for >110% Average Percentage Viewed & seamless replay loops
  - 10 rapid visual cuts (~3.0-3.6s/cut) with wide -> POV -> CCTV reticle -> macro zoom punch
  - Bouncing 1-2 word yellow/red stroke Hormozi-Horror captions (zero dark box clutter)
  - Whoosh cut SFX, CCTV static bursts, accelerating heartbeat, and 0.32s dead-silence drop before twist
"""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance


REPO_ROOT = Path(__file__).resolve().parent.parent
PY = str(REPO_ROOT / ".venv" / "bin" / "python")
ART_DIR = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c1d95f9c-ffd9-4817-b569-c6a0b4445ab7"
)


def _find_art(prefix: str) -> Path:
    matches = sorted(ART_DIR.glob(f"{prefix}_*.jpg"))
    if not matches:
        raise FileNotFoundError(f"Missing generated visual for prefix: {prefix}")
    return matches[-1]


def _make_shot(
    src: Path,
    dst: Path,
    crop_box: tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0),
    rgb_scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
    contrast: float = 1.08,
    brightness: float = 1.0,
) -> None:
    img = Image.open(src).convert("RGB")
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
    out = ImageEnhance.Contrast(out).enhance(contrast)
    out = ImageEnhance.Brightness(out).enhance(brightness)
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst, quality=93)


def prepare_v2_scenes() -> None:
    # --- Episode 09 (Hindi V2): Shaniwar Wada, Pune (10 rapid cuts) ---
    s_moon = _find_art("v2_shaniwar_moon_wide")
    s_court = _find_art("v2_shaniwar_courtyard_pov")
    s_steps = _find_art("v2_shaniwar_steps_flash")
    s_cctv = _find_art("v2_shaniwar_shadow_cctv")

    d9 = REPO_ROOT / "public/episodes/09-v2-hi-shaniwar-wada/scenes"
    _make_shot(s_cctv, d9 / "scene_01.jpg", (0.0, 0.0, 1.0, 1.0), (0.94, 1.0, 0.96), 1.12)       # Shock CCTV open
    _make_shot(s_moon, d9 / "scene_02.jpg", (0.0, 0.0, 1.0, 1.0), (0.94, 0.98, 1.04), 1.10)      # Iconic Dilli Darwaza
    _make_shot(s_court, d9 / "scene_03.jpg", (0.0, 0.0, 1.0, 1.0), (0.98, 1.0, 0.98), 1.12)      # Flashlight courtyard POV
    _make_shot(s_steps, d9 / "scene_04.jpg", (0.0, 0.0, 1.0, 1.0), (1.0, 0.98, 0.95), 1.14)      # Harsh flash basalt stairs
    _make_shot(s_moon, d9 / "scene_05.jpg", (0.14, 0.34, 0.78, 0.92), (0.96, 0.86, 0.86), 1.20)  # Tight iron-spiked gate
    _make_shot(s_court, d9 / "scene_06.jpg", (0.08, 0.24, 0.92, 0.84), (0.90, 0.96, 1.02), 1.18) # Lotus fountain macro
    _make_shot(s_cctv, d9 / "scene_07.jpg", (0.0, 0.0, 1.0, 1.0), (0.92, 1.02, 0.94), 1.18)      # CCTV w/ RED RETICLE!
    _make_shot(s_cctv, d9 / "scene_08.jpg", (0.48, 0.20, 0.98, 0.68), (0.98, 0.92, 0.92), 1.28)  # MACRO ZOOM on shadow!
    _make_shot(s_steps, d9 / "scene_09.jpg", (0.18, 0.08, 0.92, 0.72), (0.86, 0.84, 0.94), 1.24, 0.88) # Pitch black arch
    _make_shot(s_moon, d9 / "scene_10.jpg", (0.06, 0.12, 0.94, 0.94), (0.76, 0.84, 0.98), 1.20, 0.88)  # Full moon loop

    # --- Episode 10 (English V2): Beijing Ghost Subway Station 101 (10 rapid cuts) ---
    b_plat = _find_art("v2_subway_platform_cctv")
    b_tun = _find_art("v2_subway_tunnel_pov")
    b_shad = _find_art("v2_subway_shadow_cctv")
    b_car = _find_art("v2_subway_train_cctv")

    d10 = REPO_ROOT / "public/episodes/10-v2-en-beijing-ghost-subway/scenes"
    _make_shot(b_shad, d10 / "scene_01.jpg", (0.0, 0.0, 1.0, 1.0), (0.94, 1.0, 0.96), 1.14)      # Shock CCTV platform
    _make_shot(b_car, d10 / "scene_02.jpg", (0.0, 0.0, 1.0, 1.0), (0.94, 1.0, 0.96), 1.12)       # Empty midnight train car
    _make_shot(b_plat, d10 / "scene_03.jpg", (0.0, 0.0, 1.0, 1.0), (0.95, 1.0, 0.96), 1.12)      # Decaying 1969 platform
    _make_shot(b_tun, d10 / "scene_04.jpg", (0.0, 0.0, 1.0, 1.0), (0.98, 1.0, 0.98), 1.14)       # Tunnel flashlight POV
    _make_shot(b_car, d10 / "scene_05.jpg", (0.12, 0.18, 0.88, 0.88), (0.90, 0.98, 0.95), 1.20)  # Tight empty benches
    _make_shot(b_plat, d10 / "scene_06.jpg", (0.12, 0.14, 0.88, 0.78), (0.88, 0.96, 0.98), 1.20) # Dark tunnel mouth
    _make_shot(b_shad, d10 / "scene_07.jpg", (0.0, 0.0, 1.0, 1.0), (0.92, 1.02, 0.94), 1.18)     # CCTV w/ RED RETICLE!
    _make_shot(b_shad, d10 / "scene_08.jpg", (0.30, 0.25, 0.80, 0.72), (1.0, 0.90, 0.90), 1.30)  # MACRO ZOOM on figure!
    _make_shot(b_tun, d10 / "scene_09.jpg", (0.16, 0.22, 0.84, 0.78), (0.84, 0.90, 0.98), 1.24, 0.88) # Pitch black rails
    _make_shot(b_plat, d10 / "scene_10.jpg", (0.06, 0.10, 0.94, 0.90), (0.80, 0.88, 0.95), 1.22, 0.88) # Ghost station loop


V2_EPISODES = [
    {
        "compId": "ShaniwarWadaV2HI",
        "episode": {
            "id": "ep09-v2-hi-shaniwar-wada",
            "slug": "09-v2-hi-shaniwar-wada",
            "language": "hi",
            "viralMode": True,
            "viralV2": True,
            "hookBanner": "पुणे · रात 3:12 · असली रहस्य",
            "dreadWords": ["अचानक", "चीख", "सन्नाटा", "साया", "खून", "कत्ल", "बंद", "डरावनी", "गायब", "बचाओ", "काका"],
            "title": "पूर्णिमा की रात यहाँ कौन चीखता है?",
            "subtitle": "शनिवार वाड़ा, पुणे, भारत",
            "country": "India",
            "region": "Pune · Maharashtra",
            "year": "1773",
            "coordinates": "18.52° N, 73.86° E",
            "category": "historical_horror",
            "caseStatus": "HAUNTED",
            "closingQuestion": "क्या आप पूर्णिमा की रात यहाँ रुकेंगे?",
            "accentColor": "#FF3B30",
            "aspectRatio": "9:16",
            "outroHoldMs": 160,
            "voice": {"provider": "edge", "voice": "hi-IN-MadhurNeural", "rate": "+8%", "pitch": "-2Hz"},
            "audio": {"theme": "desert_ruins_india"},
            "scenes": [
                {
                    "id": "scene_01", "beat": "shock_hook", "cctvCam": "CAM-04 // SHANIWAR WADA",
                    "narration": "रात के तीन बजकर बारह मिनट... पुणे के इस बंद किले के अंदर अचानक चीखें क्यों गूँजती हैं?",
                    "cameraMotion": "punch_zoom", "atmosphere": "fog", "sfxCue": "sub_hit", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_02", "beat": "place", "cctvCam": "GATE-01 // DILLI DARWAZA",
                    "narration": "सूरज डूबते ही शनिवार वाड़ा के भारी लोहे के दरवाज़े बंद कर दिए जाते हैं।",
                    "cameraMotion": "whip_pan_left", "atmosphere": "dust", "sfxCue": "whoosh_cut", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_03", "beat": "pov_enter", "cctvCam": "GUARD-POV // FULL MOON",
                    "narration": "1773 में इसी महल के अंदर तेरह साल के युवा पेशवा नारायणराव का बेरहमी से कत्ल हुआ था।",
                    "cameraMotion": "handheld_dread", "atmosphere": "fog", "sfxCue": "cctv_static", "shockCut": True, "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_04", "beat": "stairs", "cctvCam": "GUARD-FLASH // ARCH 02",
                    "narration": "जान बचाने के लिए वह इन्हीं पत्थर की सीढ़ियों पर भागे थे।",
                    "cameraMotion": "slow_push_in", "atmosphere": "dust", "sfxCue": "whoosh_cut", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_05", "beat": "gate_lock", "cctvCam": "CAM-01 // PERIMETER",
                    "narration": "लेकिन उस रात महल के हर दरवाज़े पर सन्नाटा था और कोई मदद के लिए नहीं आया।",
                    "cameraMotion": "vertigo_creeping", "atmosphere": "fog", "sfxCue": "accelerating_heartbeat", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_06", "beat": "fountain", "cctvCam": "GUARD-POV // COURTYARD",
                    "narration": "आसपास रहने वाले लोग कहते हैं—हर पूर्णिमा की रात यहाँ हवा अचानक ठंडी हो जाती है।",
                    "cameraMotion": "drift_right", "atmosphere": "fog", "sfxCue": "whoosh_cut", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_07", "beat": "reticle_reveal", "cctvCam": "CAM-04 // MOTION ALERT",
                    "callout": {"xPct": 76, "yPct": 40, "label": "यहाँ देखो"},
                    "narration": "और इस खाली गलियारे के आखिरी कोने में एक अजीब साया दिखाई देता है।",
                    "cameraMotion": "slow_push_in", "atmosphere": "fog", "sfxCue": "cctv_static", "shockCut": True, "leadSilenceMs": 50, "tailSilenceMs": 90
                },
                {
                    "id": "scene_08", "beat": "silence_drop_twist", "cctvCam": "CAM-04 // 4X ZOOM",
                    "narration": "और अचानक सन्नाटे को चीरती हुई वही एक आवाज़ गूँजती है—काका, मुझे बचाओ!",
                    "cameraMotion": "punch_zoom", "atmosphere": "fog", "sfxCue": "silence_drop_boom", "shockCut": True, "leadSilenceMs": 320, "tailSilenceMs": 100
                },
                {
                    "id": "scene_09", "beat": "aftermath", "cctvCam": "SIGNAL LOST",
                    "narration": "ढाई सौ साल बाद भी गार्ड्स रात को इस हिस्से के पास अकेले नहीं जाते।",
                    "cameraMotion": "handheld_dread", "atmosphere": "dust", "sfxCue": "hollow_bell", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_10", "beat": "loop", "cctvCam": "CAM-04 // ARCHIVE",
                    "narration": "इसीलिए आज भी लोग डरते हैं कि...",
                    "cameraMotion": "slow_pull_out", "atmosphere": "fog", "sfxCue": "final_sting", "leadSilenceMs": 50, "tailSilenceMs": 60
                },
            ],
        },
        "social": {
            "youtubeTitle": "शनिवार वाड़ा में रात 3 बजे क्या होता है? #Shorts",
            "youtubeDescription": "पुणे के ऐतिहासिक शनिवार वाड़ा किले में 1773 की उस खौफ़नाक रात के बाद से आज भी पूर्णिमा की रात रहस्यमयी आवाज़ें सुनाई देने का दावा किया जाता है।\n\nक्या आपने कभी शनिवार वाड़ा देखा है? कमेंट में बताएं।\n\n#Shorts #ShaniwarWada #HindiHorror #PuneMystery #ScaryStories",
            "youtubeFirstComment": "0:24 पर कोने में वो साया देखा? अगर आप रात 3 बजे शनिवार वाड़ा के बाहर खड़े होते तो क्या करते? कमेंट में बताओ 👇",
            "instagramCaption": "रात 3:12 बजे — पुणे के शनिवार वाड़ा का सबसे डरावना रहस्य। 🏰🌑\n\n0:24 पर गलियारे के आखिरी कोने में ध्यान से देखो...\n\n#shaniwarwada #hindihorror #punemystery #scaryreels #indianhorror #reels",
            "instagramFirstComment": "0:24 पर उस कोने में ध्यान से देखा? क्या आप यहाँ रात को जाएंगे? 👇",
            "coverScene": "scene_07",
            "tags": ["Shaniwar Wada", "Shaniwar Wada horror", "Hindi horror shorts", "Pune haunted fort", "scary story Hindi", "CCTV horror", "Shorts"],
            "youtubeCategoryId": "24",
            "youtubePrivacy": "public",
        },
    },
    {
        "compId": "BeijingGhostSubwayV2EN",
        "episode": {
            "id": "ep10-v2-en-beijing-ghost-subway",
            "slug": "10-v2-en-beijing-ghost-subway",
            "language": "en",
            "viralMode": True,
            "viralV2": True,
            "hookBanner": "BEIJING · 3:14 AM · FORBIDDEN STOP",
            "dreadWords": ["SECRET", "FORBIDDEN", "LOCKED", "SHADOW", "DEAD", "EMPTY", "VANISHED", "STOPPED", "WATCHING", "NEVER", "ALONE"],
            "title": "China's Secret Ghost Subway Station",
            "subtitle": "Beijing Line 1 · Station 101",
            "country": "China",
            "region": "Beijing · Line 1 West",
            "year": "1969",
            "coordinates": "39.93° N, 116.16° E",
            "category": "unsolved",
            "caseStatus": "RESTRICTED",
            "closingQuestion": "Who was standing on the locked platform?",
            "accentColor": "#FF3B30",
            "aspectRatio": "9:16",
            "outroHoldMs": 160,
            "voice": {"provider": "kokoro", "kokoroVoice": "am_onyx", "kokoroSpeed": 1.08},
            "audio": {"theme": "urban_noir_china"},
            "scenes": [
                {
                    "id": "scene_01", "beat": "shock_hook", "cctvCam": "CAM-101 // LINE 1 WEST",
                    "narration": "At 3:14 AM, what happens if you stay on Beijing's last subway train past the final stop?",
                    "cameraMotion": "punch_zoom", "atmosphere": "fog", "sfxCue": "sub_hit", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_02", "beat": "train", "cctvCam": "CAR-06 // EMPTY TRAIN",
                    "narration": "Most riders think Pingguoyuan is the end of Line One—but the tracks keep going underground.",
                    "cameraMotion": "whip_pan_right", "atmosphere": "fog", "sfxCue": "whoosh_cut", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_03", "beat": "station_101", "cctvCam": "STATION 101 // RESTRICTED",
                    "narration": "Built secretly in 1969 as a military bunker line, Station 101 was erased from every public subway map.",
                    "cameraMotion": "slow_push_in", "atmosphere": "fog", "sfxCue": "cctv_static", "shockCut": True, "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_04", "beat": "tunnel", "cctvCam": "TUNNEL-02 // FLASHLIGHT",
                    "narration": "Its exits sit sealed behind heavy steel doors deep beneath western Beijing.",
                    "cameraMotion": "handheld_dread", "atmosphere": "fog", "sfxCue": "whoosh_cut", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_05", "beat": "empty_car", "cctvCam": "CAR-06 // 03:14 AM",
                    "narration": "Yet night-shift workers claim empty trains still roll slowly past the dark flickering platform.",
                    "cameraMotion": "vertigo_creeping", "atmosphere": "fog", "sfxCue": "accelerating_heartbeat", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_06", "beat": "tracks", "cctvCam": "CAM-101 // TRACK EDGE",
                    "narration": "One conductor swore the emergency brakes slammed on by themselves inside the pitch-black tunnel.",
                    "cameraMotion": "drift_left", "atmosphere": "fog", "sfxCue": "whoosh_cut", "leadSilenceMs": 50, "tailSilenceMs": 80
                },
                {
                    "id": "scene_07", "beat": "reticle_reveal", "cctvCam": "CAM-101 // MOTION DETECTED",
                    "callout": {"xPct": 55, "yPct": 47, "label": "LOOK HERE"},
                    "narration": "When he checked the platform monitor, a motionless figure was standing between the pillars.",
                    "cameraMotion": "slow_push_in", "atmosphere": "fog", "sfxCue": "cctv_static", "shockCut": True, "leadSilenceMs": 50, "tailSilenceMs": 90
                },
                {
                    "id": "scene_08", "beat": "silence_drop_twist", "cctvCam": "CAM-101 // 4X ZOOM",
                    "narration": "Every exit was locked from the outside—meaning whoever stood watching him was never supposed to be there.",
                    "cameraMotion": "punch_zoom", "atmosphere": "fog", "sfxCue": "silence_drop_boom", "shockCut": True, "leadSilenceMs": 320, "tailSilenceMs": 90
                },
                {
                    "id": "scene_09", "beat": "aftermath", "cctvCam": "SIGNAL LOST",
                    "narration": "Today, Beijing still guards the ghost stations of Line One.",
                    "cameraMotion": "handheld_dread", "atmosphere": "fog", "sfxCue": "hollow_bell", "leadSilenceMs": 50, "tailSilenceMs": 70
                },
                {
                    "id": "scene_10", "beat": "loop", "cctvCam": "CAM-101 // ARCHIVE",
                    "narration": "So next time you ride alone, never wonder...",
                    "cameraMotion": "slow_pull_out", "atmosphere": "fog", "sfxCue": "final_sting", "leadSilenceMs": 50, "tailSilenceMs": 60
                },
            ],
        },
        "social": {
            "youtubeTitle": "China's Secret Ghost Subway Station #Shorts",
            "youtubeDescription": "Built in 1969 beneath western Beijing, Station 101 (Fushouling) and Beijing Line 1's restricted military-era subway stations stayed hidden off public maps for decades.\n\nWould you step off the last train here at 3:14 AM? Comment below.\n\n#Shorts #BeijingSubway #ChinaMystery #GhostStation #CreepyShorts",
            "youtubeFirstComment": "Pause at 0:23 between the concrete pillars — if your train stopped at a station not on the map at 3:14 AM, would you step out? 👇",
            "instagramCaption": "This secret 1969 Beijing subway station was erased from every public map. 🚇🔦\n\nWatch 0:23 between the concrete pillars...\n\n#beijingsubway #chinamystery #ghoststation #horrorreels #urbanexploration #reels",
            "instagramFirstComment": "Would you step off the train if the doors opened here at 3:14 AM? 👇",
            "coverScene": "scene_07",
            "tags": ["Beijing ghost subway", "Station 101 Beijing", "Fushouling station", "China mystery", "creepy subway", "CCTV horror", "Shorts"],
            "youtubeCategoryId": "24",
            "youtubePrivacy": "public",
        },
    },
]


def main() -> None:
    print("[1/3] Preparing 20 raw CCTV & found-footage cuts for Viral V2 Shorts...", flush=True)
    prepare_v2_scenes()

    print("[2/3] Writing manifests & building Viral V2 audio + 0.32s silence-drop mixes...", flush=True)
    for item in V2_EPISODES:
        ep = item["episode"]
        ep_dir = REPO_ROOT / "episodes" / ep["slug"]
        ep_dir.mkdir(parents=True, exist_ok=True)
        ep_json = ep_dir / "episode.json"
        ep_json.write_text(json.dumps(ep, indent=2, ensure_ascii=False), encoding="utf-8")
        (ep_dir / "social.json").write_text(json.dumps(item["social"], indent=2, ensure_ascii=False), encoding="utf-8")
        subprocess.run([PY, str(REPO_ROOT / "pipeline" / "build_episode.py"), str(ep_json)], check=True)

    print("[3/3] Rendering both Viral V2 flagship Shorts + broadcast QA...", flush=True)
    for item in V2_EPISODES:
        t0 = time.time()
        comp_id = item["compId"]
        slug = item["episode"]["slug"]
        out_mp4 = REPO_ROOT / "episodes" / slug / "output.mp4"
        tmp_mp4 = REPO_ROOT / "episodes" / slug / "output_fast.mp4"
        sheet_jpg = REPO_ROOT / "episodes" / slug / "contact_sheet.jpg"

        print(f"\n=== Rendering {comp_id} -> episodes/{slug}/output.mp4 ===", flush=True)
        subprocess.run(
            [
                "npx", "remotion", "render", "src/index.ts", comp_id, str(out_mp4),
                "--codec=h264", "--crf=22", "--x264-preset=veryfast",
                "--pixel-format=yuv420p", "--jpeg-quality=85", "--concurrency=4", "--log=error",
            ],
            cwd=str(REPO_ROOT),
            check=True,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(out_mp4), "-c", "copy", "-movflags", "+faststart", str(tmp_mp4)],
            check=True,
        )
        tmp_mp4.replace(out_mp4)
        subprocess.run([PY, str(REPO_ROOT / "pipeline" / "qc_video.py"), str(out_mp4), "--contact-sheet", str(sheet_jpg)], check=True)
        print(f"=== Done {comp_id} in {time.time() - t0:.1f}s ===", flush=True)


if __name__ == "__main__":
    main()

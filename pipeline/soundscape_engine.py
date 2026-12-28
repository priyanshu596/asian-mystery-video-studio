"""
Procedural Cinematic Horror & Mystery Soundscape Engine.

Generates broadcast-grade, 100% royalty-free layered audio stems tailored to Asian mystery themes:
  1. Sub-bass tension drone + dark bowed harmonic fifths (evolves dynamically across story acts)
  2. Regional environmental Foley bed (urban Beijing midnight rain/wind, Himalayan glacial gale,
     Rajasthani desert night wind, monsoon forest mist)
  3. Frame-accurate horror punctuation SFX cues (sub_hit, hollow_bell, heartbeat_pulse,
     ice_crack, bus_rumble, riser_cut, final_sting)
  4. Sidechain-ducked broadcast mix normalized to -14 LUFS via FFmpeg.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf
from scipy import signal


SR = 48000


def _pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Voss-McCartney style spectral pink noise."""
    white = rng.standard_normal(n)
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    freqs[0] = 1.0
    spectrum = np.fft.rfft(white) / np.sqrt(freqs)
    pink = np.fft.irfft(spectrum, n=n)
    peak = np.max(np.abs(pink)) + 1e-9
    return (pink / peak).astype(np.float32)


def _bandpass(x: np.ndarray, low_hz: float, high_hz: float, order: int = 3) -> np.ndarray:
    sos = signal.butter(order, [low_hz, high_hz], btype="bandpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def _lowpass(x: np.ndarray, cutoff_hz: float, order: int = 3) -> np.ndarray:
    sos = signal.butter(order, cutoff_hz, btype="lowpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def _synth_drone(duration_s: float, theme: str) -> tuple[np.ndarray, np.ndarray]:
    """Deep dark-documentary sub-bass + detuned bowed harmonic pad in stereo."""
    n = int(duration_s * SR)
    t = np.linspace(0.0, duration_s, n, endpoint=False, dtype=np.float64)

    # Theme-specific root pitch (D1 / C#1 / E1 dark drone tuning)
    roots = {
        "urban_noir_china": 36.71,     # D1 — ominous metropolitan dread
        "himalayan_glacial": 32.70,    # C1 — vast frozen alpine abyss
        "desert_ruins_india": 38.89,   # D#1 — haunting Rajasthani tanpura fifth
        "monsoon_forest": 34.65,       # C#1 — humid eerie fog
    }
    f0 = roots.get(theme, 36.71)

    # Slow tension curve: builds across acts 1-4, drops subtly near final beat
    progress = t / max(duration_s, 1.0)
    tension = 0.42 + 0.58 * np.sin(np.clip(progress * 1.15, 0.0, 1.0) * np.pi * 0.62)
    breath = 0.88 + 0.12 * np.sin(2.0 * np.pi * 0.11 * t)

    # Stereo detuned sub + dark minor-second / fifth bowed overtones
    l_wave = (
        0.52 * np.sin(2 * np.pi * f0 * t)
        + 0.28 * np.sin(2 * np.pi * (f0 * 2.003) * t + 0.3)
        + 0.16 * np.sin(2 * np.pi * (f0 * 2.996) * t + 0.7)  # hollow fifth
        + 0.09 * np.sin(2 * np.pi * (f0 * 3.17) * t + 1.1)   # eerie minor-second rub
    )
    r_wave = (
        0.52 * np.sin(2 * np.pi * (f0 * 1.002) * t + 0.4)
        + 0.28 * np.sin(2 * np.pi * (f0 * 1.997) * t + 1.2)
        + 0.16 * np.sin(2 * np.pi * (f0 * 3.004) * t + 0.2)
        + 0.09 * np.sin(2 * np.pi * (f0 * 3.185) * t + 2.1)
    )

    # Add bowed dark cello-like high-register shimmer for Himalayan / Desert themes
    if theme == "himalayan_glacial":
        shimmer_env = 0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t)
        l_wave += 0.055 * shimmer_env * np.sin(2 * np.pi * (f0 * 8.0) * t)
        r_wave += 0.055 * shimmer_env * np.sin(2 * np.pi * (f0 * 8.015) * t + 0.8)
    elif theme == "desert_ruins_india":
        # Subtle tanpura-like drone overtone
        l_wave += 0.06 * np.sin(2 * np.pi * (f0 * 4.5) * t)
        r_wave += 0.06 * np.sin(2 * np.pi * (f0 * 6.0) * t + 0.5)

    env = tension * breath
    # Smooth fade in / out
    fade_in = int(min(1.5, duration_s * 0.1) * SR)
    fade_out = int(min(2.2, duration_s * 0.12) * SR)
    env[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    env[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)

    left = (l_wave * env * 0.26).astype(np.float32)
    right = (r_wave * env * 0.26).astype(np.float32)
    return left, right


def _synth_environment(duration_s: float, theme: str, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Place-specific environmental Foley texture bed."""
    n = int(duration_s * SR)
    t = np.linspace(0.0, duration_s, n, endpoint=False, dtype=np.float32)
    p1 = _pink_noise(n, rng)
    p2 = _pink_noise(n, rng)

    if theme == "urban_noir_china":
        # Cold midnight Beijing wet asphalt rumble + distant wind + fine rain hiss
        rumble_l = _lowpass(p1, 130.0) * 0.22
        rumble_r = _lowpass(p2, 130.0) * 0.22
        wind_mod = 0.55 + 0.45 * np.sin(2 * np.pi * 0.09 * t + 0.4)
        wind_l = _bandpass(p1, 220.0, 620.0) * wind_mod * 0.10
        wind_r = _bandpass(p2, 240.0, 660.0) * (1.0 - 0.3 * wind_mod) * 0.10
        rain_l = _bandpass(p1, 2800.0, 7500.0) * 0.032
        rain_r = _bandpass(p2, 2800.0, 7500.0) * 0.032
        return rumble_l + wind_l + rain_l, rumble_r + wind_r + rain_r

    if theme == "himalayan_glacial":
        # High-altitude howling ridge wind with eerie sweeping gusts
        gust1 = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * t)) ** 2
        gust2 = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t + 1.7)) ** 2
        howl_l = _bandpass(p1, 280.0, 920.0) * gust1 * 0.16
        howl_r = _bandpass(p2, 310.0, 980.0) * gust2 * 0.16
        sub_wind_l = _lowpass(p1, 160.0) * 0.18
        sub_wind_r = _lowpass(p2, 160.0) * 0.18
        return howl_l + sub_wind_l, howl_r + sub_wind_r

    # Desert / monsoon default
    gust = 0.5 + 0.5 * np.sin(2 * np.pi * 0.08 * t)
    bed_l = _bandpass(p1, 180.0, 700.0) * gust * 0.12 + _lowpass(p1, 120.0) * 0.15
    bed_r = _bandpass(p2, 200.0, 720.0) * (1.0 - 0.3 * gust) * 0.12 + _lowpass(p2, 120.0) * 0.15
    return bed_l, bed_r


def _render_sfx_cue(cue: str, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Synthesizes frame-accurate dark documentary SFX punctuation."""
    if cue == "sub_hit":
        dur = 2.2
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        freq = 92.0 * np.exp(-t * 2.2) + 32.0
        phase = 2 * np.pi * np.cumsum(freq) / SR
        env = np.exp(-t * 1.9) * np.minimum(1.0, t / 0.012)
        boom = (np.sin(phase) * 0.75 + np.tanh(np.sin(phase * 1.5) * 1.6) * 0.25) * env * 0.45
        return boom.astype(np.float32), boom.astype(np.float32)

    if cue == "hollow_bell":
        dur = 3.2
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        # Inharmonic bronze temple / archival bell partials
        partials = [(218.0, 0.40, 1.1), (431.0, 0.26, 1.5), (612.0, 0.18, 2.0), (985.0, 0.10, 2.7)]
        l = np.zeros(n, dtype=np.float64)
        r = np.zeros(n, dtype=np.float64)
        for f, amp, dec in partials:
            env = np.exp(-t * dec) * np.minimum(1.0, t / 0.008)
            l += amp * np.sin(2 * np.pi * f * t) * env
            r += amp * np.sin(2 * np.pi * (f * 1.004) * t + 0.4) * env
        return (l * 0.24).astype(np.float32), (r * 0.24).astype(np.float32)

    if cue == "heartbeat_pulse":
        dur = 3.6
        n = int(dur * SR)
        out = np.zeros(n, dtype=np.float64)
        for beat_t in [0.0, 0.26, 1.05, 1.31, 2.05, 2.31]:
            start = int(beat_t * SR)
            blen = int(0.24 * SR)
            if start + blen < n:
                bt = np.linspace(0, 0.24, blen, endpoint=False)
                pulse = np.sin(2 * np.pi * (58 * np.exp(-bt * 5) + 34) * bt) * np.exp(-bt * 13)
                out[start : start + blen] += pulse * 0.42
        return out.astype(np.float32), out.astype(np.float32)

    if cue == "ice_crack":
        dur = 1.6
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        burst = _bandpass(rng.standard_normal(n).astype(np.float32), 900.0, 4600.0)
        env = np.exp(-t * 9.0) * (1.0 + 0.7 * np.sin(2 * np.pi * 19 * t))
        sig = burst * env * 0.28
        # Add deep glacier thud underneath
        thud = np.sin(2 * np.pi * (68 * np.exp(-t * 3) + 28) * t) * np.exp(-t * 3.0) * 0.30
        l = (sig + thud).astype(np.float32)
        r = (np.roll(sig, 180) + thud).astype(np.float32)
        return l, r

    if cue == "riser_cut":
        dur = 2.4
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        noise = _bandpass(_pink_noise(n, rng), 300.0, 2600.0)
        swell = (t / dur) ** 2.6 * np.exp(-np.maximum(0.0, t - dur + 0.08) * 35)
        tone = np.sin(2 * np.pi * (75 + 190 * (t / dur) ** 2) * t) * swell * 0.20
        sig = (noise * swell * 0.22 + tone).astype(np.float32)
        return sig, sig

    if cue == "whoosh_cut":
        dur = 0.42
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        noise = _bandpass(_pink_noise(n, rng), 350.0, 3800.0)
        env = np.sin(np.pi * t / dur) ** 1.6
        sig = (noise * env * 0.30).astype(np.float32)
        return sig, np.roll(sig, 120).astype(np.float32)

    if cue == "cctv_static":
        dur = 0.36
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        burst = _bandpass(rng.standard_normal(n).astype(np.float32), 1200.0, 7200.0)
        hum = np.sin(2 * np.pi * 60.0 * t) * 0.25
        env = np.exp(-t * 6.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 45 * t))
        sig = ((burst * 0.28 + hum * 0.14) * env).astype(np.float32)
        return sig, np.roll(sig, 90).astype(np.float32)

    if cue == "accelerating_heartbeat":
        dur = 4.2
        n = int(dur * SR)
        out = np.zeros(n, dtype=np.float64)
        # Accelerates from ~75 BPM -> 135 BPM for peak climax dread
        beat_times = [0.0, 0.22, 0.85, 1.06, 1.58, 1.78, 2.22, 2.40, 2.78, 2.94, 3.28, 3.43, 3.74, 3.88]
        for idx_b, bt0 in enumerate(beat_times):
            start = int(bt0 * SR)
            blen = int(0.18 * SR)
            if start + blen < n:
                bt = np.linspace(0, 0.18, blen, endpoint=False)
                amp = 0.32 + 0.022 * idx_b
                pulse = np.sin(2 * np.pi * (62 * np.exp(-bt * 6) + 34) * bt) * np.exp(-bt * 15)
                out[start : start + blen] += pulse * amp
        return out.astype(np.float32), out.astype(np.float32)

    if cue == "silence_drop_boom":
        # 0.35s eerie breath then massive cinema sub-boom slam
        dur = 2.4
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        out = np.zeros(n, dtype=np.float64)
        hit_idx = int(0.32 * SR)
        rem = n - hit_idx
        th = np.linspace(0, dur - 0.32, rem, endpoint=False)
        freq = 105.0 * np.exp(-th * 2.5) + 30.0
        phase = 2 * np.pi * np.cumsum(freq) / SR
        env = np.exp(-th * 1.7) * np.minimum(1.0, th / 0.010)
        out[hit_idx:] = (np.sin(phase) * 0.78 + np.tanh(np.sin(phase * 1.5) * 1.8) * 0.22) * env * 0.52
        return out.astype(np.float32), out.astype(np.float32)

    if cue == "final_sting":
        dur = 3.4
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        env = np.exp(-t * 1.1) * np.minimum(1.0, t / 0.015)
        l = (0.55 * np.sin(2 * np.pi * 38.0 * t) + 0.25 * np.sin(2 * np.pi * 114.0 * t) + 0.14 * np.sin(2 * np.pi * 241.0 * t)) * env * 0.36
        r = (0.55 * np.sin(2 * np.pi * 38.2 * t) + 0.25 * np.sin(2 * np.pi * 114.4 * t) + 0.14 * np.sin(2 * np.pi * 242.5 * t)) * env * 0.36
        return l.astype(np.float32), r.astype(np.float32)

    # Default subtle whisper swell
    dur = 1.5
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    w = _bandpass(_pink_noise(n, rng), 500.0, 2200.0) * np.sin(np.pi * t / dur) * 0.12
    return w.astype(np.float32), np.roll(w, 240).astype(np.float32)


try:
    from .bgm_composer import render_bgm_track
except ImportError:
    from bgm_composer import render_bgm_track


def build_soundscape_and_mix(
    episode: dict[str, Any],
    narration_wav: Path,
    scene_timings: list[dict[str, Any]],
    total_duration_ms: float,
    audio_dir: Path,
) -> tuple[Path, Path]:
    """
    Synthesizes the full 3-stem horror audio stack:
      1. Studio-grade cinematic horror BGM (FluidSynth FluidR3_GM score or custom bgmTrack)
      2. Subtle sub-bass drone + regional environmental Foley bed
      3. Frame-accurate horror SFX cues (with 0.32s total silence drop before climax twist)
    Then mixes with narration using gentle sidechain ducking (keeping BGM vividly audible on
    smartphone speakers at ~-14 dB under voice, blooming in pauses) and -14 LUFS loudness mastering.
    """
    audio_cfg = episode.get("audio", {})
    theme = audio_cfg.get("theme", "urban_noir_china")
    custom_bgm = audio_cfg.get("bgmTrack")
    bgm_gain_db = float(audio_cfg.get("bgmGainDb", -8.0))
    duration_s = (total_duration_ms / 1000.0) + 0.5
    n = int(duration_s * SR)
    seed = abs(hash(episode["id"])) % (2**32)
    rng = np.random.default_rng(seed)

    # 1. Compose & master cinematic horror BGM stem (piano ostinato, music box, strings, ticking pulse)
    bgm_wav = audio_dir / "bgm.wav"
    bgm_path = render_bgm_track(
        duration_s=duration_s,
        theme=theme,
        out_wav=bgm_wav,
        seed=seed,
        custom_bgm_path=custom_bgm,
    )
    if bgm_path and bgm_path.exists():
        bgm_data, _ = sf.read(bgm_path, dtype="float32")
        if bgm_data.ndim == 1:
            bgm_data = np.stack([bgm_data, bgm_data], axis=1)
        bgm_l = np.zeros(n, dtype=np.float32)
        bgm_r = np.zeros(n, dtype=np.float32)
        copy_n = min(n, len(bgm_data))
        bgm_l[:copy_n] = bgm_data[:copy_n, 0]
        bgm_r[:copy_n] = bgm_data[:copy_n, 1]
    else:
        bgm_l = np.zeros(n, dtype=np.float32)
        bgm_r = np.zeros(n, dtype=np.float32)

    # 2. Atmospheric sub-drone & regional Foley bed (subtle foundation under the BGM)
    drone_l, drone_r = _synth_drone(duration_s, theme)
    env_l, env_r = _synth_environment(duration_s, theme, rng)

    bed_l = bgm_l * 0.92 + (drone_l + env_l) * 0.45
    bed_r = bgm_r * 0.92 + (drone_r + env_r) * 0.45

    # 3. Frame-accurate SFX cues + total 0.32s dead-silence drop on BGM & bed right before silence_drop_boom!
    sfx_l = np.zeros(n, dtype=np.float32)
    sfx_r = np.zeros(n, dtype=np.float32)
    for scene, timing in zip(episode["scenes"], scene_timings):
        cue = scene.get("sfxCue")
        if not cue:
            continue
        start_idx = int((timing["startMs"] / 1000.0) * SR)
        if cue == "silence_drop_boom" and start_idx < n:
            dip_end = min(n, start_idx + int(0.32 * SR))
            fade_len = min(int(0.025 * SR), max(1, (dip_end - start_idx) // 4))
            bed_l[start_idx:dip_end] *= 0.02
            bed_r[start_idx:dip_end] *= 0.02
            # Smooth quick recovery ramp after the boom hits
            rec_end = min(n, dip_end + fade_len)
            if rec_end > dip_end:
                ramp = np.linspace(0.02, 1.0, rec_end - dip_end, dtype=np.float32)
                bed_l[dip_end:rec_end] *= ramp
                bed_r[dip_end:rec_end] *= ramp
        c_l, c_r = _render_sfx_cue(cue, rng)
        end_idx = min(n, start_idx + len(c_l))
        if start_idx < n:
            seg = end_idx - start_idx
            sfx_l[start_idx:end_idx] += c_l[:seg]
            sfx_r[start_idx:end_idx] += c_r[:seg]

    soundscape_wav = audio_dir / "soundscape.wav"
    sf.write(soundscape_wav, np.stack([np.clip(bed_l, -0.95, 0.95), np.clip(bed_r, -0.95, 0.95)], axis=1), SR, subtype="PCM_24")

    sfx_wav = audio_dir / "sfx.wav"
    sf.write(sfx_wav, np.stack([np.clip(sfx_l, -0.95, 0.95), np.clip(sfx_r, -0.95, 0.95)], axis=1), SR, subtype="PCM_24")

    final_mix_mp3 = audio_dir / "final_mix.mp3"

    # 3-stem broadcast mix:
    # - BGM+ambient sits clearly & engagingly under narration (~-14 dB ratio, phone-speaker friendly)
    #   with gentle sidechain ducking (ratio 2.4) that blooms cleanly in pauses
    # - SFX cues punch through cleanly without getting squashed by voice ducking
    filter_complex = (
        "[0:a]asplit=2[voice_mix][voice_sc];"
        f"[1:a]volume={bgm_gain_db:.1f}dB[bed_pre];"
        "[bed_pre][voice_sc]sidechaincompress=threshold=0.03:ratio=2.4:attack=35:release=320:makeup=1[bed_ducked];"
        "[2:a]volume=-3.5dB[sfx_pre];"
        "[voice_mix][bed_ducked][sfx_pre]amix=inputs=3:duration=first:dropout_transition=2:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=9[out]"
    )

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(narration_wav),
        "-i", str(soundscape_wav),
        "-i", str(sfx_wav),
        "-filter_complex", filter_complex,
        "-map", "[out]",
        "-ar", str(SR),
        "-ac", "2",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        str(final_mix_mp3),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Audio mix failed: {res.stderr.strip()}")

    return soundscape_wav, final_mix_mp3


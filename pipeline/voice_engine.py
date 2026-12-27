"""
Multi-provider neural voiceover engine with word-level timestamps and broadcast mastering.

Providers:
  - edge (default, zero-cost): Microsoft Azure Neural TTS via edge-tts with exact WordBoundary timestamps
  - kokoro (offline): Kokoro-82M ONNX local neural TTS
  - elevenlabs (pro): ElevenLabs v2/v3 neural voice synthesis (requires ELEVENLABS_API_KEY)
  - openai (pro): OpenAI gpt-4o-mini-tts / tts-1-hd (requires OPENAI_API_KEY)
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import subprocess
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

import edge_tts
import numpy as np
import requests
import soundfile as sf


@dataclass
class WordTiming:
    word: str
    start_ms: float
    end_ms: float


@dataclass
class SceneVoiceResult:
    scene_id: str
    wav_path: str
    duration_ms: float
    speech_start_ms: float
    speech_end_ms: float
    words: list[WordTiming]


def _run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed: {res.stderr.strip()}")


def _estimate_word_timings(text: str, duration_ms: float, offset_ms: float = 0.0) -> list[WordTiming]:
    """Fallback proportional word-boundary estimator when a provider does not emit word events."""
    raw_words = [w for w in re.split(r"\s+", text.strip()) if w]
    if not raw_words:
        return []
    weights = [max(len(re.sub(r"[^A-Za-z0-9]", "", w)), 1) + (2.5 if w[-1] in ".!?" else 1.2 if w[-1] in ",;:" else 0.0) for w in raw_words]
    total_w = sum(weights)
    cursor = offset_ms
    timings: list[WordTiming] = []
    for w, wt in zip(raw_words, weights):
        span = (wt / total_w) * duration_ms
        timings.append(WordTiming(word=w, start_ms=round(cursor, 1), end_ms=round(cursor + span, 1)))
        cursor += span
    return timings


async def _synth_edge_scene(
    text: str,
    voice: str,
    rate: str,
    pitch: str,
    mp3_path: Path,
) -> list[WordTiming]:
    # Microsoft's *MultilingualNeural voices reject custom SSML pitch offsets on some endpoints.
    effective_pitch = "+0Hz" if "Multilingual" in voice else pitch
    fallback_voice = "hi-IN-SwaraNeural" if voice.startswith("hi-") else "en-US-ChristopherNeural"
    attempts = [
        (voice, rate, effective_pitch),
        (voice, rate, "+0Hz"),
        (voice, "+0%", "+0Hz"),
        (fallback_voice, rate, "+0Hz"),
    ]
    last_err: Exception | None = None
    for v, r, p in attempts:
        try:
            communicate = edge_tts.Communicate(
                text=text,
                voice=v,
                rate=r,
                pitch=p,
                boundary="WordBoundary",
            )
            words: list[WordTiming] = []
            with open(mp3_path, "wb") as f:
                async for chunk in communicate.stream():
                    ctype = chunk["type"]
                    if ctype == "audio":
                        f.write(chunk["data"])
                    elif ctype == "WordBoundary":
                        start_ms = chunk["offset"] / 10_000.0
                        dur_ms = chunk["duration"] / 10_000.0
                        words.append(
                            WordTiming(
                                word=chunk["text"],
                                start_ms=round(start_ms, 1),
                                end_ms=round(start_ms + dur_ms, 1),
                            )
                        )
            if mp3_path.exists() and mp3_path.stat().st_size > 1024:
                return words
        except Exception as exc:
            last_err = exc
            await asyncio.sleep(0.6)
    raise RuntimeError(f"Edge TTS failed across all fallback attempts: {last_err}")


def _synth_elevenlabs_scene(text: str, voice_id: str, mp3_path: Path) -> list[WordTiming]:
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY is not set in environment.")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    resp = requests.post(
        url,
        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
        json={
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.45,
                "similarity_boost": 0.78,
                "style": 0.35,
                "use_speaker_boost": True,
            },
        },
        timeout=60,
    )
    resp.raise_for_status()
    mp3_path.write_bytes(resp.content)
    return []


def _synth_openai_scene(text: str, voice: str, mp3_path: Path) -> list[WordTiming]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in environment.")
    resp = requests.post(
        "https://api.openai.com/v1/audio/speech",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": "tts-1-hd", "voice": voice or "onyx", "input": text, "speed": 0.92},
        timeout=60,
    )
    resp.raise_for_status()
    mp3_path.write_bytes(resp.content)
    return []


def _probe_duration_ms(audio_path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(audio_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(res.stdout.strip()) * 1000.0


_KOKORO_INSTANCE = None


def _get_kokoro():
    global _KOKORO_INSTANCE
    if _KOKORO_INSTANCE is not None:
        return _KOKORO_INSTANCE
    from kokoro_onnx import Kokoro

    repo_root = Path(__file__).resolve().parent.parent
    models_dir = repo_root / ".models"
    models_dir.mkdir(parents=True, exist_ok=True)
    model_path = models_dir / "kokoro-v1.0.int8.onnx"
    voices_path = models_dir / "voices-v1.0.bin"
    base_url = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
    if not model_path.exists():
        resp = requests.get(f"{base_url}/kokoro-v1.0.int8.onnx", timeout=180)
        resp.raise_for_status()
        model_path.write_bytes(resp.content)
    if not voices_path.exists():
        resp = requests.get(f"{base_url}/voices-v1.0.bin", timeout=180)
        resp.raise_for_status()
        voices_path.write_bytes(resp.content)
    _KOKORO_INSTANCE = Kokoro(str(model_path), str(voices_path))
    return _KOKORO_INSTANCE


def _synth_kokoro_scene(text: str, voice: str, speed: float, wav_out: Path) -> list[WordTiming]:
    kokoro = _get_kokoro()
    lang = "en-gb" if voice.startswith("b") else "en-us"
    samples, sr = kokoro.create(text, voice=voice, speed=speed, lang=lang)
    sf.write(wav_out, samples, sr, subtype="PCM_24")
    return []


def synthesize_episode_voiceover(
    episode: dict[str, Any],
    audio_dir: Path,
) -> tuple[Path, list[dict[str, Any]], float]:
    """
    Synthesizes per-scene narration, applies studio documentary mastering, pads natural dramatic
    silences between scenes, and returns:
      (master_wav_path, scene_timings_list, total_duration_ms)
    """
    audio_dir.mkdir(parents=True, exist_ok=True)
    voice_cfg = episode.get("voice", {})
    provider = os.getenv("TTS_PROVIDER", voice_cfg.get("provider", "edge")).lower()
    voice_name = voice_cfg.get("voice", "en-US-AndrewMultilingualNeural")
    kokoro_voice = voice_cfg.get("kokoroVoice", "am_onyx")
    kokoro_speed = float(voice_cfg.get("kokoroSpeed", 0.90))
    rate = voice_cfg.get("rate", "-7%")
    pitch = voice_cfg.get("pitch", "-3Hz")

    sr = 48000
    full_chunks: list[np.ndarray] = []
    scene_timings: list[dict[str, Any]] = []
    cursor_ms = 0.0

    for idx, scene in enumerate(episode["scenes"]):
        scene_id = scene["id"]
        text = scene["narration"].strip()
        lead_ms = float(scene.get("leadSilenceMs", 450 if idx == 0 else 320))
        tail_ms = float(scene.get("tailSilenceMs", 520 if idx < len(episode["scenes"]) - 1 else 1400))

        raw_mp3 = audio_dir / f"{scene_id}_raw.mp3"
        raw_wav = audio_dir / f"{scene_id}_raw.wav"
        src_audio = raw_mp3

        words: list[WordTiming] = []
        if provider == "kokoro":
            src_audio = audio_dir / f"{scene_id}_kokoro.wav"
            words = _synth_kokoro_scene(text, kokoro_voice, kokoro_speed, src_audio)
        elif provider == "elevenlabs" and os.getenv("ELEVENLABS_API_KEY"):
            voice_id = os.getenv("ELEVENLABS_VOICE_ID", voice_cfg.get("elevenlabsVoiceId", "pNInz6obpgDQGcFmaJgB"))
            words = _synth_elevenlabs_scene(text, voice_id, raw_mp3)
        elif provider == "openai" and os.getenv("OPENAI_API_KEY"):
            words = _synth_openai_scene(text, voice_cfg.get("openaiVoice", "onyx"), raw_mp3)
        else:
            words = asyncio.run(_synth_edge_scene(text, voice_name, rate, pitch, raw_mp3))

        # Convert to 48kHz mono float WAV and trim trailing dead air cleanly
        _run_ffmpeg([
            "-i", str(src_audio),
            "-af", "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-55dB,areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-55dB,areverse",
            "-ar", str(sr),
            "-ac", "1",
            "-c:a", "pcm_f32le",
            str(raw_wav),
        ])
        if src_audio != raw_mp3:
            src_audio.unlink(missing_ok=True)

        samples, file_sr = sf.read(raw_wav, dtype="float32")
        if samples.ndim > 1:
            samples = samples.mean(axis=1)
        speech_dur_ms = (len(samples) / file_sr) * 1000.0

        if not words:
            words = _estimate_word_timings(text, speech_dur_ms, offset_ms=0.0)
        else:
            # Clamp word end timestamps within trimmed audio duration
            max_w_end = max((w.end_ms for w in words), default=speech_dur_ms)
            if max_w_end > speech_dur_ms and max_w_end > 0:
                scale = speech_dur_ms / max_w_end
                words = [
                    WordTiming(
                        word=w.word,
                        start_ms=round(w.start_ms * scale, 1),
                        end_ms=round(w.end_ms * scale, 1),
                    )
                    for w in words
                ]

        lead_samples = np.zeros(int(sr * (lead_ms / 1000.0)), dtype=np.float32)
        tail_samples = np.zeros(int(sr * (tail_ms / 1000.0)), dtype=np.float32)
        scene_block = np.concatenate([lead_samples, samples, tail_samples])
        full_chunks.append(scene_block)

        scene_start_ms = cursor_ms
        speech_start_ms = cursor_ms + lead_ms
        speech_end_ms = speech_start_ms + speech_dur_ms
        scene_end_ms = speech_end_ms + tail_ms

        abs_words = [
            {
                "word": w.word,
                "startMs": round(speech_start_ms + w.start_ms, 1),
                "endMs": round(speech_start_ms + w.end_ms, 1),
            }
            for w in words
        ]

        scene_timings.append(
            {
                "id": scene_id,
                "startMs": round(scene_start_ms, 1),
                "endMs": round(scene_end_ms, 1),
                "speechStartMs": round(speech_start_ms, 1),
                "speechEndMs": round(speech_end_ms, 1),
                "durationMs": round(scene_end_ms - scene_start_ms, 1),
                "words": abs_words,
            }
        )
        cursor_ms = scene_end_ms

        # Clean intermediate per-scene files
        raw_mp3.unlink(missing_ok=True)
        raw_wav.unlink(missing_ok=True)

    concat_wav = audio_dir / "narration_raw.wav"
    master_wav = audio_dir / "narration_master.wav"
    full_audio = np.concatenate(full_chunks)
    sf.write(concat_wav, full_audio, sr, subtype="PCM_24")

    # Broadcast documentary voice mastering chain:
    # - High-pass 70Hz rumble cut
    # - Close-mic documentary warmth (+2.8 dB @ 135 Hz)
    # - Subtle nasal de-mud (-1.5 dB @ 420 Hz)
    # - Crisp storytelling intelligibility (+1.8 dB @ 3100 Hz)
    # - Gentle broadcast compression + soft intimate dark room echo
    # - Normalize speech bus to -15 LUFS
    voice_filter = (
        "highpass=f=70,"
        "equalizer=f=135:t=q:w=1.2:g=2.8,"
        "equalizer=f=420:t=q:w=1.4:g=-1.5,"
        "equalizer=f=3100:t=q:w=1.4:g=1.8,"
        "acompressor=threshold=-20dB:ratio=3:attack=8:release=140:makeup=2,"
        "aecho=0.88:0.82:28|54:0.10|0.05,"
        "loudnorm=I=-15:TP=-1.5:LRA=8"
    )
    _run_ffmpeg([
        "-i", str(concat_wav),
        "-af", voice_filter,
        "-ar", str(sr),
        "-ac", "2",
        "-c:a", "pcm_s24le",
        str(master_wav),
    ])
    concat_wav.unlink(missing_ok=True)

    return master_wav, scene_timings, round(cursor_ms, 1)

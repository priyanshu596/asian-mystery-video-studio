"""
Studio-Grade Cinematic Horror & Mystery BGM Composer (100% Royalty-Free).

Generates original, gripping, phone-speaker-audible dark horror background music
using multi-instrument MIDI orchestration rendered through FluidSynth + FluidR3_GM
studio SoundFont (Acoustic Grand Piano, Music Box, Celesta, Bowed/Tremolo Strings,
Cello, Timpani, Sitar/Koto/Shakuhachi, and Suspense Clockwork Percussion), then
mastered through a cinema hall EQ + reverb chain with a clean vocal pocket so
narration stays crystal clear.

Also supports dropping in any custom royalty-free MP3/WAV via episode["audio"]["bgmTrack"].
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any

import mido
from mido import Message, MetaMessage, MidiFile, MidiTrack, bpm2tempo

SR = 48000
DEFAULT_SF2_CANDIDATES = [
    Path("/usr/share/sounds/sf2/FluidR3_GM.sf2"),
    Path("/usr/share/sounds/sf2/default-GM.sf2"),
    Path("/usr/share/sounds/sf2/TimGM6mb.sf2"),
]


def _find_soundfont() -> Path | None:
    for sf2 in DEFAULT_SF2_CANDIDATES:
        if sf2.exists():
            return sf2
    return None


def _add_note(events: list[tuple[int, Message]], start_tick: int, dur_tick: int, ch: int, note: int, vel: int) -> None:
    vel = max(1, min(127, vel))
    note = max(21, min(108, note))
    events.append((start_tick, Message("note_on", channel=ch, note=note, velocity=vel, time=0)))
    events.append((start_tick + max(1, dur_tick), Message("note_off", channel=ch, note=note, velocity=0, time=0)))


def _events_to_track(
    name: str,
    ch: int,
    program: int | None,
    events: list[tuple[int, Message]],
    volume: int = 100,
    pan: int = 64,
    reverb: int = 92,
) -> MidiTrack:
    track = MidiTrack()
    track.append(MetaMessage("track_name", name=name, time=0))
    if program is not None:
        track.append(Message("program_change", channel=ch, program=program, time=0))
    track.append(Message("control_change", channel=ch, control=7, value=max(0, min(127, volume)), time=0))
    track.append(Message("control_change", channel=ch, control=10, value=max(0, min(127, pan)), time=0))
    track.append(Message("control_change", channel=ch, control=91, value=max(0, min(127, reverb)), time=0))

    # Sort by tick, placing note_off before note_on at identical ticks
    events.sort(key=lambda item: (item[0], 0 if item[1].type == "note_off" else 1))
    last_tick = 0
    for tick, msg in events:
        delta = max(0, tick - last_tick)
        track.append(msg.copy(time=delta))
        last_tick = tick
    return track


def _theme_palette(theme: str) -> dict[str, Any]:
    """Musical palettes tuned for Asian horror & true-crime mystery Shorts."""
    if theme == "desert_ruins_india":
        # D Phrygian Dominant / Haunted Palace (Shaniwar Wada, Bhangarh, Kuldhara)
        return {
            "bpm": 96,
            "root": 50,  # D3
            # 4-bar minor/Phrygian progression: Dm -> Eb(bII dread!) -> Gm -> A7(b9)
            "chords": [
                [50, 57, 62, 65],  # Dm
                [51, 58, 63, 67],  # Eb (Phrygian tension!)
                [43, 55, 58, 62],  # Gm
                [45, 52, 57, 61],  # A major dominant (harmonic minor pull)
            ],
            "ostinato": [
                [62, 65, 69, 70, 69, 65, 63, 62],  # D4 F4 A4 Bb4 A4 F4 Eb4 D4
                [63, 67, 70, 74, 70, 67, 65, 63],  # Eb4 G4 Bb4 D5 ...
                [62, 67, 70, 74, 70, 67, 65, 62],  # Gm arpeggio
                [61, 64, 69, 70, 69, 64, 62, 61],  # C#4 E4 A4 Bb4 (chilling!)
            ],
            "ghost_top": [86, 82, 81, 79, 86, 87, 81, 85],  # High haunted music box notes
            "ethnic_program": 104,  # GM Sitar
            "ethnic_notes": [50, 51, 55, 57],
            "bell_program": 10,     # GM Music Box
        }

    if theme == "himalayan_glacial":
        # C Minor Frozen Abyss (Roopkund, Lop Nur)
        return {
            "bpm": 92,
            "root": 48,  # C3
            "chords": [
                [48, 55, 60, 63],  # Cm
                [44, 51, 56, 60],  # Ab
                [41, 48, 53, 56],  # Fm
                [43, 50, 55, 59],  # G
            ],
            "ostinato": [
                [60, 63, 67, 72, 67, 63, 62, 60],
                [60, 63, 68, 72, 68, 63, 62, 60],
                [60, 65, 68, 72, 68, 65, 63, 60],
                [59, 62, 67, 71, 67, 62, 60, 59],
            ],
            "ghost_top": [84, 79, 80, 77, 84, 86, 79, 83],
            "ethnic_program": 52,  # GM Choir Aahs (cold ghostly wind choir)
            "ethnic_notes": [60, 56, 53, 55],
            "bell_program": 8,     # GM Celesta
        }

    if theme == "monsoon_forest":
        # C# Minor Mist & Whisper (Jatinga Valley)
        return {
            "bpm": 94,
            "root": 49,  # C#3
            "chords": [
                [49, 56, 61, 64],  # C#m
                [45, 52, 57, 61],  # A
                [42, 49, 54, 57],  # F#m
                [44, 51, 56, 60],  # G#
            ],
            "ostinato": [
                [61, 64, 68, 69, 68, 64, 63, 61],
                [61, 64, 69, 73, 69, 64, 63, 61],
                [61, 66, 69, 73, 69, 66, 64, 61],
                [60, 63, 68, 69, 68, 63, 61, 60],
            ],
            "ghost_top": [85, 81, 80, 78, 85, 84, 80, 81],
            "ethnic_program": 45,  # GM Pizzicato Strings (raindrop pluck dread)
            "ethnic_notes": [61, 57, 54, 56],
            "bell_program": 10,    # GM Music Box
        }

    # Default: urban_noir_china — D Minor Subterranean Thriller (Beijing Subway, Bus 375, Fengmen, Inunaki)
    return {
        "bpm": 100,
        "root": 50,  # D3
        "chords": [
            [50, 57, 62, 65],  # Dm
            [46, 53, 58, 62],  # Bb
            [43, 50, 55, 58],  # Gm
            [45, 52, 57, 61],  # A7
        ],
        "ostinato": [
            [62, 69, 65, 69, 64, 69, 61, 69],  # Classic horror thriller pedal motif (D-A-F-A-E-A-C#-A)
            [62, 70, 65, 70, 64, 70, 62, 70],  # Tension shift on Bb
            [62, 67, 70, 67, 65, 67, 64, 67],  # Gm creeping run
            [61, 69, 64, 69, 67, 69, 65, 64],  # Dominant suspense climb
        ],
        "ghost_top": [86, 81, 82, 81, 86, 88, 85, 81],
        "ethnic_program": 107,  # GM Koto (dark eerie Asian pluck)
        "ethnic_notes": [62, 58, 55, 57],
        "bell_program": 10,     # GM Music Box
    }


def _compose_horror_midi(duration_s: float, theme: str, midi_path: Path, seed: int) -> None:
    """Writes a dynamically escalating 6-track cinematic horror score to MIDI."""
    pal = _theme_palette(theme)
    bpm = pal["bpm"]
    tpb = 480  # ticks per quarter note
    tempo = bpm2tempo(bpm)

    total_beats = int((duration_s * bpm / 60.0) + 8)
    total_bars = max(8, (total_beats + 3) // 4)

    mid = MidiFile(ticks_per_beat=tpb)

    # Meta tempo track
    meta = MidiTrack()
    meta.append(MetaMessage("set_tempo", tempo=tempo, time=0))
    meta.append(MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    mid.tracks.append(meta)

    piano_ev: list[tuple[int, Message]] = []
    bell_ev: list[tuple[int, Message]] = []
    strings_ev: list[tuple[int, Message]] = []
    tremolo_ev: list[tuple[int, Message]] = []
    bass_ev: list[tuple[int, Message]] = []
    ethnic_ev: list[tuple[int, Message]] = []
    perc_ev: list[tuple[int, Message]] = []

    eighth = tpb // 2
    bar_ticks = tpb * 4

    for bar in range(total_bars):
        progress = bar / max(1, total_bars - 1)
        chord_idx = bar % 4
        chord = pal["chords"][chord_idx]
        ost = pal["ostinato"][chord_idx]
        bar_start = bar * bar_ticks

        # Escalating tension arc: Hook (0.0-0.18) -> Build (0.18-0.55) -> Dread Climax (0.55-0.92) -> Twist linger
        intensity = 0.62 + 0.38 * min(1.0, progress * 1.18)
        if progress > 0.92:
            intensity *= 0.80

        # 1. Dark Grand Piano creeping 8th-note ostinato (from bar 0 for instant hook!)
        for step, note in enumerate(ost):
            t0 = bar_start + step * eighth
            # Slight expressive accent on beats 1 and 3
            accent = 10 if step in (0, 4) else (5 if step in (2, 6) else 0)
            vel = int((56 + accent) * intensity)
            # Humanize slightly using deterministic offset
            jitter = ((bar * 7 + step * 13 + seed) % 5) - 2
            _add_note(piano_ev, t0, int(eighth * 1.45), 0, note, vel + jitter)

        # Low ominous piano octave hit on beat 1 every 2 bars
        if bar % 2 == 0:
            _add_note(piano_ev, bar_start, tpb * 3, 0, chord[0] - 12, int(68 * intensity))

        # 2. Haunted Music Box / Celesta ghost melody (enters immediately on bar 0, shines on phone speakers!)
        if bar % 2 == 0 or progress > 0.45:
            top_a = pal["ghost_top"][(bar * 2) % len(pal["ghost_top"])]
            top_b = pal["ghost_top"][(bar * 2 + 1) % len(pal["ghost_top"])]
            _add_note(bell_ev, bar_start + tpb, tpb * 2, 1, top_a, int(58 * intensity))
            _add_note(bell_ev, bar_start + tpb * 3, int(tpb * 1.5), 1, top_b, int(48 * intensity))

        # 3. Brooding String Ensemble pad (enters gently at bar 1, thickens through story)
        if bar >= 1:
            str_vel = int((46 + 34 * progress) * intensity)
            for n_idx, note in enumerate(chord):
                _add_note(strings_ev, bar_start, bar_ticks - 20, 2, note + (12 if n_idx == 3 else 0), str_vel)

        # 4. High Tremolo Horror Strings (enters in Act 2 -> Act 4 for spine-chilling tension!)
        if progress >= 0.30:
            trem_vel = int(42 + 44 * ((progress - 0.30) / 0.70))
            _add_note(tremolo_ev, bar_start, bar_ticks - 20, 3, chord[2] + 12, trem_vel)
            if progress >= 0.58:
                # Add unsettling semitone/minor-2nd horror rub on high strings!
                _add_note(tremolo_ev, bar_start + tpb * 2, tpb * 2 - 20, 3, chord[2] + 13, int(trem_vel * 0.72))

        # 5. Deep Cello & Orchestral Timpani pulse
        _add_note(bass_ev, bar_start, tpb * 4 - 30, 4, chord[0] - 12, int(74 * intensity))
        if bar % 2 == 1 or progress >= 0.45:
            _add_note(bass_ev, bar_start + tpb * 2, tpb * 2 - 30, 4, chord[0] - 12, int(64 * intensity))

        # 6. Regional Asian Mystery signature instrument (Sitar / Koto / Choir / Pizzicato)
        eth_note = pal["ethnic_notes"][chord_idx]
        if bar % 2 == 0:
            _add_note(ethnic_ev, bar_start + eighth, tpb * 2, 5, eth_note, int(62 * intensity))
        elif progress >= 0.40:
            _add_note(ethnic_ev, bar_start + tpb * 2 + eighth, tpb, 5, eth_note + 7, int(54 * intensity))

        # 7. Urgent Suspense Clockwork Tick & Muffled Heartbeat Kick (Zack D. / True-Crime retention engine!)
        for beat in range(4):
            bt = bar_start + beat * tpb
            # Crisp clockwork rim/tick on every beat (doubles to 8th notes after 45%!)
            tick_vel = int((46 if beat in (0, 2) else 34) * intensity)
            _add_note(perc_ev, bt, 60, 9, 77 if beat % 2 == 0 else 76, tick_vel)  # Low/High Woodblock clock tick
            if progress >= 0.42:
                _add_note(perc_ev, bt + eighth, 45, 9, 42, int(36 * intensity))  # Crisp closed hi-hat suspense tick
        # Deep muffled pulse kick on beat 1 (and beat 3 in climax)
        _add_note(perc_ev, bar_start, 120, 9, 36, int(74 * intensity))
        if progress >= 0.35:
            _add_note(perc_ev, bar_start + tpb * 2 + eighth, 100, 9, 36, int(58 * intensity))
        if progress >= 0.65 and bar % 2 == 1:
            _add_note(perc_ev, bar_start + tpb * 3, 120, 9, 41, int(62 * intensity))  # Low floor tom dread hit

    mid.tracks.append(_events_to_track("DarkPiano", 0, 0, piano_ev, volume=108, pan=56, reverb=104))
    mid.tracks.append(_events_to_track("HauntedBox", 1, pal["bell_program"], bell_ev, volume=86, pan=74, reverb=118))
    mid.tracks.append(_events_to_track("HorrorStrings", 2, 48, strings_ev, volume=92, pan=64, reverb=112))
    mid.tracks.append(_events_to_track("TremoloDread", 3, 44, tremolo_ev, volume=82, pan=48, reverb=116))
    mid.tracks.append(_events_to_track("DarkCello", 4, 42, bass_ev, volume=102, pan=64, reverb=84))
    mid.tracks.append(_events_to_track("RegionalTheme", 5, pal["ethnic_program"], ethnic_ev, volume=84, pan=80, reverb=110))
    mid.tracks.append(_events_to_track("SuspenseClock", 9, None, perc_ev, volume=84, pan=64, reverb=54))

    mid.save(str(midi_path))


def render_bgm_track(
    duration_s: float,
    theme: str,
    out_wav: Path,
    seed: int = 42,
    custom_bgm_path: str | None = None,
) -> Path | None:
    """
    Produces a broadcast-mastered, 48kHz stereo horror/mystery BGM WAV stem sized to `duration_s`.
    Uses custom_bgm_path if supplied, otherwise composes an original FluidSynth cinema score.
    """
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    raw_wav = out_wav.with_suffix(".raw.wav")

    if custom_bgm_path and Path(custom_bgm_path).exists():
        # Loop or trim user-provided royalty-free music file
        prep_cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-stream_loop", "-1", "-i", str(custom_bgm_path),
            "-t", f"{duration_s:.3f}",
            "-ar", str(SR), "-ac", "2",
            str(raw_wav),
        ]
        res = subprocess.run(prep_cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Custom BGM prep failed: {res.stderr.strip()}")
    else:
        sf2 = _find_soundfont()
        fluidsynth_bin = shutil.which("fluidsynth")
        if not sf2 or not fluidsynth_bin:
            return None

        midi_path = out_wav.with_suffix(".mid")
        _compose_horror_midi(duration_s, theme, midi_path, seed)

        cmd = [
            fluidsynth_bin,
            "-ni",
            "-F", str(raw_wav),
            "-r", str(SR),
            "-g", "0.85",
            "-R", "1",
            "-C", "1",
            str(sf2),
            str(midi_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not raw_wav.exists():
            raise RuntimeError(f"FluidSynth BGM render failed: {res.stderr.strip()}")
        midi_path.unlink(missing_ok=True)

    # Dark Cinema Hall Mastering Chain:
    # - Clean sub mud (<65Hz) so SFX sub-booms punch cleanly
    # - Gentle vocal-pocket dip at 1.6kHz (-2.5dB) so narration stays 100% intelligible
    # - Phone-speaker upper-mid shimmer at 650Hz & 3.2kHz (+1.8dB) so piano/music box/ticks hook immediately
    # - Dark hall stereo reverb + smooth fade-in/out + target -17 LUFS before sidechain ducking
    fade_out_start = max(0.0, duration_s - 1.2)
    af = (
        f"atrim=0:{duration_s:.3f},asetpts=PTS-STARTPTS,"
        "highpass=f=65,lowpass=f=10500,"
        "equalizer=f=650:t=q:w=1.2:g=1.8,"
        "equalizer=f=1650:t=q:w=1.5:g=-2.6,"
        "equalizer=f=3200:t=q:w=1.3:g=1.6,"
        "aecho=0.82:0.76:48|96:0.26|0.15,"
        "acompressor=threshold=-20dB:ratio=2.4:attack=15:release=180:makeup=2,"
        f"afade=t=in:st=0:d=0.45,afade=t=out:st={fade_out_start:.3f}:d=1.2,"
        "loudnorm=I=-17:TP=-2.0:LRA=8"
    )
    master_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(raw_wav),
        "-af", af,
        "-ar", str(SR), "-ac", "2",
        "-c:a", "pcm_s24le",
        str(out_wav),
    ]
    res2 = subprocess.run(master_cmd, capture_output=True, text=True)
    raw_wav.unlink(missing_ok=True)
    if res2.returncode != 0:
        raise RuntimeError(f"BGM mastering failed: {res2.stderr.strip()}")

    return out_wav

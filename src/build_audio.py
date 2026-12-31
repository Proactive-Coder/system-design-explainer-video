#!/opt/pyenv/shims/python3
"""Generate neural TTS narration, clean phrase captions, subtle transition chimes,
and exact timeline.json for the 10-minute System Design video.
"""

import asyncio
import json
import math
import os
import re
import socket
import subprocess
import wave
from pathlib import Path

import edge_tts
import numpy as np

from script_data import CHAPTERS

_orig_getaddrinfo = socket.getaddrinfo


def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)


socket.getaddrinfo = _ipv4_getaddrinfo

BASE_DIR = Path("/home/antigravity/system_design_video")
CACHE_DIR = BASE_DIR / "audio_cache"
TIMELINE_PATH = BASE_DIR / "timeline.json"
MASTER_AUDIO_WAV = BASE_DIR / "master_audio.wav"

VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+6%"  # Base synthesis rate
TEMPO = 1.28  # Crisp, natural YouTube-style pacing (~10 min total)
SAMPLE_RATE = 48000

CHAPTER_INTRO_DUR = 1.35  # Chapter title transition card before beat 1
BEAT_GAP = 0.22           # Short breathing room between beats
CHAPTER_END_PAD = 0.40    # Pause at end of each chapter
OUTRO_PAD = 1.4           # Gentle end hold


def parse_srt_time(ts: str) -> float:
    h, m, rest = ts.strip().split(":")
    s, ms = rest.replace(",", ".").split(".")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def parse_srt(srt_text: str, tempo: float = 1.0) -> list[dict]:
    entries = []
    stripped = srt_text.strip()
    if stripped.startswith("{"):
        for line in stripped.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("type") in ("SentenceBoundary", "WordBoundary") and obj.get("text"):
                t0 = (obj["offset"] / 1e7) / tempo
                t1 = t0 + (obj["duration"] / 1e7) / tempo
                entries.extend(split_caption_entry(t0, t1, obj["text"].strip()))
        if entries:
            return entries

    blocks = re.split(r"\n\s*\n", stripped)
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) >= 3 and "-->" in lines[1]:
            t0_s, t1_s = lines[1].split("-->")
            t0 = parse_srt_time(t0_s) / tempo
            t1 = parse_srt_time(t1_s) / tempo
            text = " ".join(lines[2:])
            entries.extend(split_caption_entry(t0, t1, text))
    return entries


def split_caption_entry(t0: float, t1: float, text: str, max_chars: int = 74) -> list[dict]:
    """Split long cues proportionally into concise 1-2 line subtitles."""
    words = text.split()
    if len(text) <= max_chars or len(words) <= 6:
        return [{"start": t0, "end": t1, "text": text}]

    chunks = []
    cur = []
    for w in words:
        candidate = " ".join(cur + [w])
        if len(candidate) > max_chars and cur:
            chunks.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        chunks.append(" ".join(cur))

    total_chars = sum(len(c) for c in chunks)
    dur = max(0.1, t1 - t0)
    out = []
    cursor = t0
    for idx, ch in enumerate(chunks):
        frac = len(ch) / max(1, total_chars)
        seg_dur = dur * frac if idx < len(chunks) - 1 else max(0.05, t1 - cursor)
        out.append({"start": cursor, "end": cursor + seg_dur, "text": ch})
        cursor += seg_dur
    return out


def ffprobe_duration(path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def decode_audio_float(path: Path, tempo: float = TEMPO) -> np.ndarray:
    """Decode mp3 via ffmpeg to mono float32 PCM at SAMPLE_RATE with pitch-preserving tempo."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if abs(tempo - 1.0) > 0.005:
        cmd.extend(["-af", f"atempo={tempo:.4f}"])
    cmd.extend([
        "-f",
        "f32le",
        "-acodec",
        "pcm_f32le",
        "-ac",
        "1",
        "-ar",
        str(SAMPLE_RATE),
        "pipe:1",
    ])
    res = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(res.stdout, dtype=np.float32).copy()


def synth_chapter_chime(dur: float = 1.4) -> np.ndarray:
    """Generate a warm, soft polyphonic harmonic swell for chapter transitions."""
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float64)
    # Soft warm Fmaj9 / Cmaj9 pad chord frequencies
    freqs = [261.63, 329.63, 392.00, 493.88, 587.33]
    amps = [0.28, 0.24, 0.22, 0.16, 0.12]
    sig = np.zeros(n, dtype=np.float64)
    for f, a in zip(freqs, amps):
        sig += a * np.sin(2.0 * math.pi * f * t)
    # Smooth exponential envelope with soft attack
    attack = np.clip(t / 0.08, 0.0, 1.0)
    decay = np.exp(-3.2 * np.maximum(0.0, t - 0.05))
    env = (attack ** 1.5) * decay
    # Slight low-pass feel by attenuating edge clicks
    fade_out = np.clip((dur - t) / 0.15, 0.0, 1.0)
    sig = sig * env * fade_out * 0.10  # Subtle -20 dB level
    return sig.astype(np.float32)


def synth_beat_tick(dur: float = 0.14) -> np.ndarray:
    """Very subtle soft glass marimba tap for beat transitions."""
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float64)
    sig = 0.65 * np.sin(2.0 * math.pi * 660.0 * t) + 0.35 * np.sin(2.0 * math.pi * 1320.0 * t)
    attack = np.clip(t / 0.008, 0.0, 1.0)
    decay = np.exp(-26.0 * t)
    return (sig * attack * decay * 0.045).astype(np.float32)


async def synth_one_beat(sem: asyncio.Semaphore, beat: dict, force: bool = False):
    mp3_path = CACHE_DIR / f"{beat['id']}.mp3"
    srt_path = CACHE_DIR / f"{beat['id']}.srt"
    meta_path = CACHE_DIR / f"{beat['id']}.json"

    text = beat["narration"].strip()
    if (
        not force
        and mp3_path.exists()
        and mp3_path.stat().st_size > 1000
        and srt_path.exists()
        and srt_path.stat().st_size > 10
        and meta_path.exists()
    ):
        meta = json.loads(meta_path.read_text())
        if meta.get("text") == text and meta.get("rate") == RATE and meta.get("voice") == VOICE:
            return

    tmp_mp3 = CACHE_DIR / f"{beat['id']}.tmp.mp3"
    tmp_srt = CACHE_DIR / f"{beat['id']}.tmp.srt"
    async with sem:
        for attempt in range(8):
            try:
                communicate = edge_tts.Communicate(text, VOICE, rate=RATE)
                await asyncio.wait_for(communicate.save(str(tmp_mp3), str(tmp_srt)), timeout=30.0)
                if tmp_mp3.stat().st_size < 1000:
                    raise RuntimeError("Empty mp3 produced")
                tmp_mp3.replace(mp3_path)
                tmp_srt.replace(srt_path)
                meta_path.write_text(json.dumps({"text": text, "rate": RATE, "voice": VOICE}))
                print(f"  Synthesized {beat['id']} ({mp3_path.stat().st_size} bytes)", flush=True)
                await asyncio.sleep(0.8)
                return
            except Exception as exc:
                print(f"  Retry {attempt + 1} for {beat['id']}: {exc}", flush=True)
                tmp_mp3.unlink(missing_ok=True)
                tmp_srt.unlink(missing_ok=True)
                if attempt == 7:
                    raise
                await asyncio.sleep(2.0 * (attempt + 1))


async def synthesize_all():
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(1)
    for ch in CHAPTERS:
        for beat in ch["beats"]:
            await synth_one_beat(sem, beat)


def build_timeline_and_audio():
    timeline_chapters = []
    all_captions = []
    chime_wave = synth_chapter_chime()
    tick_wave = synth_beat_tick()

    cursor = 0.0
    audio_events = []  # (start_sec, np.ndarray)

    for ch_idx, ch in enumerate(CHAPTERS):
        ch_start = cursor
        intro_start = cursor
        intro_end = cursor + CHAPTER_INTRO_DUR
        audio_events.append((intro_start + 0.05, chime_wave))
        cursor = intro_end

        beat_entries = []
        for b_idx, beat in enumerate(ch["beats"]):
            mp3_path = CACHE_DIR / f"{beat['id']}.mp3"
            srt_path = CACHE_DIR / f"{beat['id']}.srt"
            pcm = decode_audio_float(mp3_path, tempo=TEMPO)
            dur = len(pcm) / float(SAMPLE_RATE)

            if b_idx > 0:
                audio_events.append((max(0.0, cursor - 0.10), tick_wave))

            beat_start = cursor
            beat_end = cursor + dur
            audio_events.append((beat_start, pcm))

            srt_entries = parse_srt(srt_path.read_text(), tempo=TEMPO)
            if not srt_entries:
                srt_entries = split_caption_entry(0.0, dur, beat["narration"])

            beat_captions = []
            for cap in srt_entries:
                c_abs = {
                    "start": round(beat_start + cap["start"], 3),
                    "end": round(beat_start + min(dur, cap["end"]), 3),
                    "text": cap["text"],
                }
                beat_captions.append(c_abs)
                all_captions.append(c_abs)

            beat_entries.append({
                "id": beat["id"],
                "cue": beat["cue"],
                "start": round(beat_start, 3),
                "end": round(beat_end, 3),
                "audio_dur": round(dur, 3),
                "panel_title": beat["panel_title"],
                "panel_items": beat["panel_items"],
                "captions": beat_captions,
            })

            cursor = beat_end
            if b_idx < len(ch["beats"]) - 1:
                cursor += BEAT_GAP

        cursor += CHAPTER_END_PAD
        if ch_idx == len(CHAPTERS) - 1:
            cursor += OUTRO_PAD

        ch_end = cursor
        timeline_chapters.append({
            "id": ch["id"],
            "code": ch["code"],
            "title": ch["title"],
            "subtitle": ch["subtitle"],
            "users_label": ch["users_label"],
            "qps_label": ch["qps_label"],
            "latency_label": ch["latency_label"],
            "accent": ch["accent"],
            "start": round(ch_start, 3),
            "intro_end": round(intro_end, 3),
            "end": round(ch_end, 3),
            "beats": beat_entries,
        })

    total_duration = round(cursor, 3)
    total_samples = int(math.ceil(total_duration * SAMPLE_RATE)) + SAMPLE_RATE
    mix = np.zeros(total_samples, dtype=np.float32)

    for start_s, wave_arr in audio_events:
        idx = int(round(start_s * SAMPLE_RATE))
        end_idx = min(total_samples, idx + len(wave_arr))
        if end_idx > idx:
            mix[idx:end_idx] += wave_arr[: end_idx - idx]

    # Soft limiter / peak normalization to -1 dBFS
    peak = float(np.max(np.abs(mix))) if len(mix) else 1.0
    if peak > 0.89:
        mix = mix * (0.89 / peak)

    exact_samples = int(round(total_duration * SAMPLE_RATE))
    mix = mix[:exact_samples]
    pcm_i16 = np.clip(mix * 32767.0, -32768.0, 32767.0).astype(np.int16)
    stereo_i16 = np.column_stack([pcm_i16, pcm_i16]).ravel()

    with wave.open(str(MASTER_AUDIO_WAV), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(stereo_i16.tobytes())

    timeline = {
        "fps": 24,
        "width": 1920,
        "height": 1080,
        "total_duration": total_duration,
        "voice": VOICE,
        "rate": RATE,
        "chapters": timeline_chapters,
        "captions": all_captions,
    }
    TIMELINE_PATH.write_text(json.dumps(timeline, indent=2))
    return timeline


def main():
    print("Synthesizing neural narration beats via edge-tts...")
    asyncio.run(synthesize_all())
    print("Assembling timeline and master audio...")
    tl = build_timeline_and_audio()
    tot = tl["total_duration"]
    mins, secs = divmod(tot, 60.0)
    print(f"Total video duration: {int(mins)}m {secs:05.2f}s ({tot:.2f}s)")
    for ch in tl["chapters"]:
        print(
            f"  Ch {ch['code']} [{ch['start']:6.2f}s -> {ch['end']:6.2f}s] "
            f"({ch['end'] - ch['start']:5.2f}s): {ch['title']}"
        )


if __name__ == "__main__":
    main()

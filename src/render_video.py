#!/usr/bin/python3
"""Parallel 1920x1080 Cairo -> FFmpeg MP4 video renderer with exact frame sync & MP4 chapters."""

import argparse
import json
import multiprocessing
import subprocess
import sys
import time
from pathlib import Path

import cairo

BASE_DIR = Path("/home/antigravity/system_design_video")
sys.path.insert(0, str(BASE_DIR))

from scenes import render_frame  # noqa: E402

TIMELINE_PATH = BASE_DIR / "timeline.json"
MASTER_AUDIO_WAV = BASE_DIR / "master_audio.wav"
SEGMENTS_DIR = BASE_DIR / "segments"
PREVIEW_DIR = BASE_DIR / "previews"
OUTPUT_MP4 = BASE_DIR / "system_design_1_to_10M_users.mp4"


def render_preview_frames(timeline: dict):
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    w, h = timeline["width"], timeline["height"]
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surface)

    # Render mid-point frame of every beat across all 10 chapters + 1 intro
    for ch in timeline["chapters"]:
        for b in ch["beats"]:
            t = (b["start"] + b["end"]) / 2.0
            render_frame(ctx, timeline, ch, t)
            out_png = PREVIEW_DIR / f"{b['id']}_{b['cue']}.png"
            surface.write_to_png(str(out_png))
    print(f"Wrote all beat previews into {PREVIEW_DIR}")

    # Also render chapter 01 intro overlay
    ch0 = timeline["chapters"][0]
    render_frame(ctx, timeline, ch0, ch0["start"] + 0.8)
    surface.write_to_png(str(PREVIEW_DIR / "ch_01_intro_overlay.png"))


def _render_chapter_worker(args):
    timeline, ch, f_start, f_end = args
    fps = timeline["fps"]
    w = timeline["width"]
    h = timeline["height"]
    seg_path = SEGMENTS_DIR / f"chapter_{ch['code']}.mp4"

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surface)

    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "pipe:0",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "18",
        "-threads",
        "1",
        "-pix_fmt",
        "yuv420p",
        "-g",
        str(fps * 2),
        str(seg_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    t0 = time.time()
    n_frames = f_end - f_start
    for idx, f_idx in enumerate(range(f_start, f_end)):
        t = f_idx / float(fps)
        render_frame(ctx, timeline, ch, t)
        surface.flush()
        proc.stdin.write(surface.get_data())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed on chapter {ch['code']} with code {rc}")
    elapsed = time.time() - t0
    print(f"  [worker] Chapter {ch['code']} finished ({n_frames} frames in {elapsed:.1f}s)", flush=True)
    return ch["code"], n_frames, elapsed, str(seg_path)


def write_ffmetadata(timeline: dict, meta_path: Path):
    lines = [";FFMETADATA1", "title=System Design: Scaling a Web App from 1 to 10 Million Users", ""]
    for ch in timeline["chapters"]:
        start_ms = int(round(ch["start"] * 1000))
        end_ms = int(round(ch["end"] * 1000))
        lines.extend([
            "[CHAPTER]",
            "TIMEBASE=1/1000",
            f"START={start_ms}",
            f"END={end_ms}",
            f"title=Chapter {ch['code']}: {ch['title']}",
            "",
        ])
    meta_path.write_text("\n".join(lines))


def write_srt(timeline: dict, srt_path: Path):
    def _fmt(sec: float) -> str:
        ms = int(round(sec * 1000))
        h, rem = divmod(ms, 3600_000)
        m, rem = divmod(rem, 60_000)
        s, ms = divmod(rem, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    blocks = []
    for idx, cap in enumerate(timeline["captions"], start=1):
        blocks.append(f"{idx}\n{_fmt(cap['start'])} --> {_fmt(cap['end'])}\n{cap['text']}\n")
    srt_path.write_text("\n".join(blocks))


def render_full_video(timeline: dict, workers: int = 4, only_chapters: list[int] | None = None):
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    fps = timeline["fps"]
    total_frames = int(round(timeline["total_duration"] * fps))

    tasks = []
    chapters = timeline["chapters"]
    for idx, ch in enumerate(chapters):
        f_start = int(round(ch["start"] * fps))
        f_end = total_frames if idx == len(chapters) - 1 else int(round(chapters[idx + 1]["start"] * fps))
        seg_path = SEGMENTS_DIR / f"chapter_{ch['code']}.mp4"
        if only_chapters is None or ch["id"] in only_chapters or not seg_path.exists():
            tasks.append((timeline, ch, f_start, f_end))

    print(f"Rendering {len(tasks)} chapter(s) ({timeline['total_duration']:.2f}s @ {fps}fps) across {workers} workers...")
    t0 = time.time()
    if tasks:
        with multiprocessing.Pool(processes=min(workers, len(tasks))) as pool:
            results = pool.map(_render_chapter_worker, tasks)
        for code, n_f, el, path in results:
            print(f"  Chapter {code}: {n_f} frames rendered in {el:.1f}s -> {path}")

    concat_list = SEGMENTS_DIR / "concat.txt"
    concat_lines = [
        "file '{}'".format(SEGMENTS_DIR / f"chapter_{ch['code']}.mp4")
        for ch in chapters
    ]
    concat_list.write_text("\n".join(concat_lines) + "\n")

    meta_path = SEGMENTS_DIR / "chapters.ffmeta"
    write_ffmetadata(timeline, meta_path)
    write_srt(timeline, BASE_DIR / "system_design_1_to_10M_users.srt")

    print("Muxing video chapters + master audio + metadata into final 1080p MP4...")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-i",
            str(MASTER_AUDIO_WAV),
            "-i",
            str(meta_path),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "2",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(OUTPUT_MP4),
        ],
        check=True,
    )
    print(f"Done in {time.time() - t0:.1f}s -> {OUTPUT_MP4}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="Render 1 sample PNG per chapter")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--chapters", type=int, nargs="*", default=None, help="Only re-render these chapter IDs")
    args = parser.parse_args()

    timeline = json.loads(TIMELINE_PATH.read_text())
    if args.preview:
        render_preview_frames(timeline)
    else:
        render_full_video(timeline, workers=args.workers, only_chapters=args.chapters)


if __name__ == "__main__":
    main()

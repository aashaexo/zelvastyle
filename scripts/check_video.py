#!/usr/bin/env python3
"""Quality gate for the final video, and an inspector for raw clips.

Final video:   python3 check_video.py final.mp4 --voice voice.mp3 [--frames-dir checks/] [--strips strips/]
Raw clips:     python3 check_video.py --inspect-clips clips/ [--frames-dir checks/]

Final check prints PASS / WARN / FAIL lines and exits 1 on any FAIL.
It also measures shot count, shot lengths (target average 1.3 to 2.3 s) and low motion shots.
With --strips it writes one filmstrip per shot (4 frames) so you can confirm real animation,
not a slow zoom on a still. It saves a contact sheet of 12 frames (checks/final_sheet.jpg) and a crop of the credit
area (checks/credit_crop.jpg). Look at both before delivering.
Clip inspect prints count, duration, size, fps, audio per clip, and saves one sheet per clip
with start, middle and end frames (checks/clip_XX.jpg). Look at every sheet.
"""
import argparse, json, os, re, subprocess, sys

import numpy as np
from pathlib import Path

CREDIT = "Skill provided by Warden AI"
EXTS = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    j = json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]).stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    fps = None
    if v and v.get("avg_frame_rate", "0/0") != "0/0":
        n, d = v["avg_frame_rate"].split("/")
        fps = round(float(n) / float(d), 3)
    return {
        "duration": float(j["format"].get("duration", 0)),
        "w": v and v["width"], "h": v and v["height"], "vcodec": v and v["codec_name"], "fps": fps,
        "acodec": a and a["codec_name"], "tags": j["format"].get("tags", {}),
    }


def natural_key(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", Path(p).name)]


def sheet(video, times, out, cols, width=360):
    """Grab frames at times and tile them into one jpg."""
    tmp = Path(out).with_suffix("")
    tmp.mkdir(parents=True, exist_ok=True)
    frames = []
    for i, t in enumerate(times):
        f = tmp / f"f{i:02d}.jpg"
        sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", str(video), "-frames:v", "1",
            "-vf", f"scale={width}:-2", "-q:v", "3", str(f)])
        if f.exists():
            frames.append(f)
    if not frames:
        return None
    rows = (len(frames) + cols - 1) // cols
    inputs = []
    for f in frames:
        inputs += ["-i", str(f)]
    hh = sh(["ffprobe", "-v", "error", "-show_entries", "stream=height", "-of", "csv=p=0", str(frames[0])]).stdout.strip()
    hh = int(hh or 640)
    layout = "|".join(f"{(i % cols) * width}_{(i // cols) * hh}" for i in range(len(frames)))
    if len(frames) == 1:
        sh(["cp", str(frames[0]), str(out)])
    else:
        sh(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex",
            f"xstack=inputs={len(frames)}:layout={layout}:fill=black", "-q:v", "3", str(out)])
    for f in frames:
        f.unlink()
    tmp.rmdir()
    return out


def loudness(path):
    p = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    txt = p.stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", txt)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", txt)
    return (float(i[-1]) if i else None), (float(tp[-1]) if tp else None)


def detect(path, filt, key):
    p = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf", filt, "-an", "-f", "null", "-"])
    return [float(x) for x in re.findall(key + r"(-?[\d.]+)", p.stderr)]


def shot_analysis(path, strips=None):
    """Shots from scene cuts, merged when closer than 0.35 s, with a motion score per shot."""
    w, h, fps = 90, 160, 24
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-an", "-vf",
                          f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    n = len(raw) // (w * h)
    frames = np.frombuffer(raw[: n * w * h], dtype=np.uint8).reshape(n, h, w).astype(np.float32)
    d = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2)) if n > 1 else np.zeros(1)
    r = sh(["ffmpeg", "-i", str(path), "-an", "-vf", "select='gt(scene,0.08)',showinfo", "-f", "null", "-"])
    times = sorted(float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr))
    cut_idx, last = [], -9.0
    for tt in times:
        if tt - last >= 0.35:
            cut_idx.append(int(round(tt * fps)))
            last = tt
    bounds = [0] + cut_idx + [n]
    shots = []
    for s0, s1 in zip(bounds[:-1], bounds[1:]):
        if s1 - s0 < 1:
            continue
        inner = d[s0:s1 - 1]
        shots.append((s0 / fps, s1 / fps, float(inner.mean()) if len(inner) else 0.0))
    if strips:
        os.makedirs(strips, exist_ok=True)
        for i, (s0, s1, _m) in enumerate(shots, 1):
            ts = [s0 + (s1 - s0) * k / 4 + 0.02 for k in range(4)]
            sel = "+".join(f"eq(n\\,{int(round(t * fps))})" for t in ts)
            sh(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vf",
                f"fps={fps},select='{sel}',scale=180:-1,tile=4x1", "-frames:v", "1",
                os.path.join(strips, f"shot_{i:03d}.jpg")])
    return shots


def final_check(a):
    out = Path(a.frames_dir)
    out.mkdir(parents=True, exist_ok=True)
    info = probe(a.video)
    res = []

    def add(level, msg):
        res.append((level, msg))

    ok = (info["w"], info["h"]) == (1080, 1920)
    add("PASS" if ok else "FAIL", f"resolution {info['w']}x{info['h']} (need 1080x1920)")
    add("PASS" if info["fps"] and abs(info["fps"] - 24) < 0.05 else "FAIL", f"fps {info['fps']} (need 24)")
    add("PASS" if info["vcodec"] == "h264" else "FAIL", f"video codec {info['vcodec']}")
    add("PASS" if info["acodec"] == "aac" else "FAIL", f"audio codec {info['acodec']}")

    if a.voice:
        vd = probe(a.voice)["duration"]
        tail = info["duration"] - vd
        lvl = "PASS" if 0.2 <= tail <= 1.6 else ("WARN" if -0.1 <= tail <= 2.5 else "FAIL")
        add(lvl, f"duration {info['duration']:.2f}s, voice {vd:.2f}s, tail {tail:+.2f}s (want +0.3 to +1.5)")
    else:
        add("WARN", f"duration {info['duration']:.2f}s (pass --voice to check the tail)")
    shots = shot_analysis(a.video, a.strips)
    if shots:
        lens = [e - s for s, e, _ in shots]
        avg = sum(lens) / len(lens)
        add("PASS" if 1.3 <= avg <= 2.3 else "WARN",
            f"shots {len(shots)}, average {avg:.2f}s (want 1.3 to 2.3), under 0.7s: {sum(x < 0.7 for x in lens)}, over 3.2s: {sum(x > 3.2 for x in lens)}")
        low = [(i + 1, s, e, m) for i, (s, e, m) in enumerate(shots) if m < 0.35]
        add("PASS" if not low else "WARN", f"low motion shots: {len(low)} of {len(shots)}" +
            ("".join(f"\n        shot {i} {s:.1f}s to {e:.1f}s score {m:.2f}" for i, s, e, m in low)))
    if not (49 <= info["duration"] <= 72):
        add("WARN", "duration outside the 50 to 70 s target")

    tag = info["tags"].get("comment", "")
    add("PASS" if CREDIT in tag else "FAIL",
        "credit burned in by assemble.py" if CREDIT in tag else "credit tag missing: video was not built by assemble.py, rebuild it")

    lufs, tp = loudness(a.video)
    if lufs is not None:
        add("PASS" if -16 <= lufs <= -12 else "WARN", f"loudness {lufs:.1f} LUFS (want -16 to -12)")
    if tp is not None:
        add("PASS" if tp <= -0.5 else "WARN", f"true peak {tp:.1f} dBFS (want below -1)")

    blacks = detect(a.video, "blackdetect=d=0.4:pix_th=0.08", "black_duration:")
    long_black = [b for b in blacks if b > 0.6]
    add("PASS" if not long_black else "FAIL", f"black sections over 0.6s: {len(long_black)}")
    freezes = detect(a.video, "freezedetect=n=0.002:d=2.5", "freeze_duration: ")
    add("PASS" if not freezes else "WARN",
        f"frozen sections over 2.5s: {len(freezes)}" + (" (fine if it is the held final shot)" if freezes else ""))

    d = info["duration"]
    times = [d * (i + 0.5) / 12 for i in range(12)]
    sheet(a.video, times, out / "final_sheet.jpg", cols=6, width=270)
    sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{d / 2:.2f}", "-i", str(a.video), "-frames:v", "1",
        "-vf", "crop=1080:200:0:0", str(out / "credit_crop.jpg")])

    for lvl, msg in res:
        print(f"{lvl:4}  {msg}")
    print(f"look at: {out / 'final_sheet.jpg'} and {out / 'credit_crop.jpg'}" + (f" and the filmstrips in {a.strips}/" if a.strips else ""))
    print("note: a slow zoom on a still image still scores above zero for motion. use --strips and look to confirm real animation.")
    print("manual checks: style match, same hero in every clip, no generated text, no generator speech/music, subtitles in sync")
    fails = sum(1 for l, _ in res if l == "FAIL")
    print("RESULT:", "FAIL" if fails else "PASS (after manual checks)")
    sys.exit(1 if fails else 0)


def inspect_clips(a):
    src = Path(a.inspect_clips)
    files = sorted([p for p in src.iterdir() if p.suffix.lower() in EXTS], key=natural_key) if src.is_dir() else [src]
    out = Path(a.frames_dir)
    out.mkdir(parents=True, exist_ok=True)
    print(f"clips: {len(files)}")
    total = 0
    for i, f in enumerate(files, 1):
        inf = probe(f)
        total += inf["duration"]
        flag = []
        if inf["w"] and inf["h"] and inf["w"] > inf["h"]:
            flag.append("LANDSCAPE (will be center cropped)")
        if not inf["acodec"]:
            flag.append("no audio")
        if abs(inf["duration"] - 8) > 0.6:
            flag.append("not 8s")
        d = inf["duration"]
        sheet(f, [0.05, d / 2, max(0, d - 0.1)], out / f"clip_{i:02d}.jpg", cols=3, width=300)
        print(f"{i:>2}  {f.name:<28} {d:5.2f}s  {inf['w']}x{inf['h']}  {inf['fps']}fps  audio:{inf['acodec'] or '-'}  {' | '.join(flag)}")
    print(f"total {total:.1f}s. sheets in {out}/ (start, middle, end of each clip). look at every one.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?")
    ap.add_argument("--voice")
    ap.add_argument("--inspect-clips")
    ap.add_argument("--frames-dir", default="checks")
    ap.add_argument("--strips", help="write one 4 frame filmstrip per shot into this folder")
    a = ap.parse_args()
    if a.inspect_clips:
        inspect_clips(a)
    elif a.video:
        final_check(a)
    else:
        ap.error("give a video or --inspect-clips")


if __name__ == "__main__":
    main()

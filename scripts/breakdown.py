#!/usr/bin/env python3
"""Shot timeline of a reference video, as a markdown block, plus one frame per shot.

Usage: python3 breakdown.py ref.mp4 [--frames-dir references/frames/ref1] [--threshold 0.3]
Prints markdown to stdout (append it to reference-video-breakdowns.md), then fill in
the "what we see" and "camera" columns by looking at the saved frames.
"""
import argparse, re, subprocess
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--frames-dir")
    ap.add_argument("--threshold", type=float, default=0.3)
    a = ap.parse_args()
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", a.video]).decode().strip())
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-an", "-vf",
                        f"select='gt(scene,{a.threshold})',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True)
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", p.stderr)]
    bounds = [0.0] + [c for c in cuts if c > 0.3] + [dur]
    shots = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1) if bounds[i + 1] - bounds[i] > 0.15]

    fd = Path(a.frames_dir) if a.frames_dir else None
    if fd:
        fd.mkdir(parents=True, exist_ok=True)
    name = Path(a.video).name
    lens = [e - s for s, e in shots]
    print(f"\n## {name}\nduration {dur:.1f}s · {len(shots)} shots · average {sum(lens) / len(lens):.2f}s · "
          f"shortest {min(lens):.2f}s · longest {max(lens):.2f}s\n")
    print("| # | start | end | length | what we see | camera |\n|---|---|---|---|---|---|")
    for i, (s, e) in enumerate(shots, 1):
        if fd:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{(s + e) / 2:.3f}", "-i", a.video,
                            "-frames:v", "1", "-vf", "scale=360:-2", str(fd / f"shot_{i:03d}.jpg")])
        print(f"| {i} | {s:.2f} | {e:.2f} | {e - s:.2f} |  |  |")


if __name__ == "__main__":
    main()

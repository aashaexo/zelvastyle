#!/usr/bin/env python3
"""Turn words.json into an 8 second clip plan with suggested shot cuts.

Usage:
  python3 plan_clips.py words.json [--voice voice.mp3] [--script script.txt] -o plan.json
  python3 plan_clips.py --estimate script.txt -o plan.json      (no voiceover yet, 2.75 words/s)

Prints a short summary per clip and writes plan.json:
{ "duration", "clip_count", "clips": [ { "index", "start", "end", "text",
   "boundaries": [ {"t", "kind"} ], "cuts": [0.0, ..., 8.0] } ], "script_diff": ... }
Times inside "boundaries" and "cuts" are relative to the clip start.
"""
import argparse, difflib, json, math, re, subprocess, sys

CLIP = 8.0
WPS = 2.75


def probe_duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "default=nw=1:nk=1", path]).decode().strip()
    return float(out)


def estimate_words(text):
    toks = text.split()
    words, t = [], 0.3
    for tok in toks:
        d = 1.0 / WPS * (0.6 + 0.4 * min(len(tok), 10) / 5)
        words.append({"word": tok, "start": round(t, 3), "end": round(t + d * 0.85, 3)})
        t += d
        if tok[-1] in ".!?":
            t += 0.35
        elif tok[-1] in ",;:":
            t += 0.15
    return words


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def boundaries(words):
    out = []
    for i, w in enumerate(words):
        last = w["word"].rstrip('"\')')
        kind = None
        if last.endswith((".", "!", "?")):
            kind = "sentence"
        elif last.endswith((",", ";", ":")) or last.endswith(("-", "—")):
            kind = "clause"
        if kind:
            nxt = words[i + 1]["start"] if i + 1 < len(words) else w["end"] + 0.3
            out.append({"t": round((w["end"] + nxt) / 2, 3), "kind": kind})
    return out


def word_gaps(words):
    return [round((words[i]["end"] + words[i + 1]["start"]) / 2, 3) for i in range(len(words) - 1)]


def plan_cuts(cands, gaps, lo=0.8, hi=2.4, target=1.5):
    """cands: [(t, weight)] relative to clip; gaps: word gaps relative to clip."""
    cuts, t = [0.0], 0.0
    while CLIP - t > hi:
        window = [(c, wgt) for c, wgt in cands if t + lo <= c <= t + hi and CLIP - c >= lo]
        if window:
            c = min(window, key=lambda x: abs(x[0] - (t + target)) - x[1])[0]
        else:
            g = [x for x in gaps if t + lo <= x <= t + hi and CLIP - x >= lo]
            c = min(g, key=lambda x: abs(x - (t + target))) if g else t + target
        cuts.append(round(c, 2))
        t = c
    # one more cut if the tail is long and a good boundary exists
    tail = [(c, wgt) for c, wgt in cands if t + lo <= c <= CLIP - lo]
    if CLIP - t > 2.2 and tail:
        cuts.append(round(max(tail, key=lambda x: x[1] - abs(x[0] - (t + target)))[0], 2))
    cuts.append(CLIP)
    return cuts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="?")
    ap.add_argument("--voice", help="voiceover file, used for exact duration")
    ap.add_argument("--script", help="script text, to report differences from what was spoken")
    ap.add_argument("--estimate", help="script text, build an estimated plan without a voiceover")
    ap.add_argument("-o", "--out", default="plan.json")
    a = ap.parse_args()

    if a.estimate:
        words = estimate_words(open(a.estimate).read())
        duration = words[-1]["end"] + 0.4
        estimated = True
    else:
        if not a.words:
            sys.exit("give words.json or --estimate script.txt")
        words = json.load(open(a.words))
        duration = probe_duration(a.voice) if a.voice else words[-1]["end"] + 0.3
        estimated = False

    n = math.ceil((duration + 0.5) / CLIP)
    bnds = boundaries(words)
    gaps = word_gaps(words)
    clips = []
    for k in range(n):
        s, e = k * CLIP, (k + 1) * CLIP
        cw = [w for w in words if s <= (w["start"] + w["end"]) / 2 < e]
        cb = [{"t": round(b["t"] - s, 2), "kind": b["kind"]} for b in bnds if s < b["t"] < e]
        cands = [(b["t"], 0.6 if b["kind"] == "sentence" else 0.3) for b in cb]
        cg = [round(g - s, 2) for g in gaps if s < g < e]
        clips.append({
            "index": k + 1, "start": s, "end": e,
            "text": " ".join(w["word"] for w in cw),
            "boundaries": cb,
            "cuts": plan_cuts(cands, cg),
        })

    diff = None
    if a.script:
        sw = [norm(x) for x in open(a.script).read().split() if norm(x)]
        vw = [norm(w["word"]) for w in words if norm(w["word"])]
        sm = difflib.SequenceMatcher(a=sw, b=vw, autojunk=False)
        changes = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != "equal":
                changes.append({"script": " ".join(sw[i1:i2]), "spoken": " ".join(vw[j1:j2])})
        diff = {"match": round(sm.ratio(), 3), "changes": changes[:40]}

    plan = {"duration": round(duration, 3), "estimated": estimated, "clip_count": n,
            "clips": clips, "script_diff": diff}
    json.dump(plan, open(a.out, "w"), indent=1)

    print(f"duration {duration:.2f}s  clips {n}  {'(ESTIMATED timing)' if estimated else ''}")
    for c in clips:
        print(f"clip {c['index']:>2}  {int(c['start'])//60}:{int(c['start'])%60:02d}-{int(c['end'])//60}:{int(c['end'])%60:02d}  cuts {c['cuts']}")
        print(f"          {c['text'][:110]}")
    if diff:
        print(f"script vs spoken match {diff['match']:.0%}, {len(diff['changes'])} differences (see plan.json)")


if __name__ == "__main__":
    main()

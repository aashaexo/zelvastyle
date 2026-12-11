#!/usr/bin/env python3
"""Transcribe a voiceover into words.json: [{"word","start","end"}, ...].

Usage: python3 transcribe.py voice.mp3 -o words.json [--model small] [--language en]
Installs faster-whisper with pip if it is missing.
"""
import argparse, json, subprocess, sys


def ensure_faster_whisper():
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        print("installing faster-whisper ...", file=sys.stderr)
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q",
                               "--break-system-packages", "faster-whisper"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("-o", "--out", default="words.json")
    ap.add_argument("--model", default="small", help="tiny, base, small, medium (small is a good CPU default)")
    ap.add_argument("--language", default="en")
    ap.add_argument("--prompt", default=None, help="optional script text to help spelling of names")
    a = ap.parse_args()

    ensure_faster_whisper()
    from faster_whisper import WhisperModel

    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(a.audio, language=a.language, word_timestamps=True,
                                      vad_filter=False, initial_prompt=a.prompt)
    words = []
    for seg in segments:
        for w in seg.words or []:
            t = w.word.strip()
            if t:
                words.append({"word": t, "start": round(w.start, 3), "end": round(w.end, 3)})
    # fix tiny overlaps and zero length words
    for i, w in enumerate(words):
        if w["end"] <= w["start"]:
            w["end"] = round(w["start"] + 0.08, 3)
        if i and w["start"] < words[i - 1]["end"]:
            w["start"] = words[i - 1]["end"]
    with open(a.out, "w") as f:
        json.dump(words, f, indent=1)
    dur = info.duration
    print(f"words: {len(words)}  audio duration: {dur:.2f}s  last word end: {words[-1]['end'] if words else 0:.2f}s  -> {a.out}")


if __name__ == "__main__":
    main()

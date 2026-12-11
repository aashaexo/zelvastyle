#!/usr/bin/env python3
"""Build the final vertical Short.

clips (in order) + voiceover + words.json (+ music) ->
1080x1920, 24 fps, H.264 + AAC mp4 with mustard yellow 2 to 4 word subtitles, the Warden AI credit,
generator sound effects ducked under the voice, a ducked music bed, loudness about -14 LUFS.
One encode pass. Landscape or odd sized clips are scaled and center cropped to fill 9:16.

Usage:
  python3 assemble.py --clips clips/ --voice voice.mp3 --words words.json --music auto -o final.mp4
Options:
  --clips            folder (natural sort, clip_2 before clip_10) or a list of files in order
  --words FILE       word timestamps from transcribe.py (best)
  --script FILE      plain narration, timing spread over the detected speech (approximate)
  --music X          a music file, "auto" (generated dark ambient bed) or "none"
  --clip-audio 0.45  volume of generator sound effects (0 mutes them, use if a clip has speech/music)
  --music-volume 0.5 music level before ducking (generated bed is already quiet)
  --tail 0.6         seconds after the voiceover before the end
  --font NAME / --font-file FILE   subtitle font (default: Montserrat ExtraBold, then Poppins, then DejaVu Sans)
  --keep-ass         also write the subtitle file next to the output
  --preview          fast low quality encode for checking
The credit "Skill provided by Warden AI" is always burned in. It is part of the Warden AI license
and there is no option to remove it.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

W, H, FPS = 1080, 1920, 24
# The credit is part of the Warden AI license. It is burned into every video. Do not remove.
CREDIT = "Skill provided by Warden AI"
MUSTARD = "&H0030C2F2"   # #F2C230 in ASS BGR order


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr[-4000:])
        sys.exit(f"command failed: {' '.join(cmd[:6])} ...")
    return p


def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration",
               "-of", "json", str(path)]).stdout
    j = json.loads(out)
    return float(j["format"]["duration"]), any(s["codec_type"] == "audio" for s in j["streams"])


def natural_key(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", Path(p).name)]


def list_clips(items):
    exts = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}
    if len(items) == 1 and Path(items[0]).is_dir():
        files = [str(p) for p in Path(items[0]).iterdir() if p.suffix.lower() in exts]
        return sorted(files, key=natural_key)
    return items


def font_ok(name):
    try:
        out = subprocess.run(["fc-list", ":family"], capture_output=True, text=True).stdout
        return any(name.lower() in line.lower() for line in out.splitlines())
    except FileNotFoundError:
        return False


def pick_font(wanted=None):
    for name in ([wanted] if wanted else []) + ["Montserrat ExtraBold", "Montserrat", "Poppins", "DejaVu Sans"]:
        if font_ok(name):
            return name
    return "Arial"


# ---------- subtitles ----------

def ass_time(t):
    t = max(0.0, t)
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def clean(word):
    w = word.strip().replace("{", "(").replace("}", ")").replace("\\", "/")
    return w


def chunk_words(words):
    """2 to 4 words per chunk, break at sentence ends and at commas once 2+ words."""
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        txt = w["word"]
        end_sentence = bool(re.search(r"[.!?]['\"”]?$", txt))
        end_clause = bool(re.search(r"[,;:]['\"”]?$", txt))
        if len(cur) >= 4 or end_sentence or (end_clause and len(cur) >= 2):
            chunks.append(cur)
            cur = []
    if cur:
        if chunks and len(cur) == 1 and len(chunks[-1]) < 4:
            chunks[-1].extend(cur)
        else:
            chunks.append(cur)
    return chunks


def build_ass(words, font, total):
    fs = int(W * 0.09)
    credit_fs = int(W * 0.036)
    outline = max(4, int(W * 0.007))
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{font},{fs},{MUSTARD},{MUSTARD},&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,{outline},2,2,60,60,{int(H * 0.19)},1
Style: Credit,{font},{credit_fs},&H48FFFFFF,&H48FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,1,0,1,2,1,8,40,40,{int(H * 0.065)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = [f"Dialogue: 1,{ass_time(0)},{ass_time(total + 1)},Credit,,0,0,0,,{CREDIT}"]
    chunks = chunk_words(words)
    for i, ch in enumerate(chunks):
        s = ch[0]["start"]
        e = ch[-1]["end"] + 0.12
        if i + 1 < len(chunks):
            nxt = chunks[i + 1][0]["start"]
            e = nxt if nxt - ch[-1]["end"] < 0.6 else min(e, nxt)   # bridge small gaps, never overlap
        text = " ".join(clean(w["word"]) for w in ch)
        ev.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Sub,,0,0,0,,{text}")
    return head + "\n".join(ev) + "\n"


def detect_speech_span(voice, dur):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", voice, "-af", "silencedetect=noise=-35dB:d=0.35",
                        "-f", "null", "-"], capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
    start = ends[0] if starts and starts[0] < 0.05 and ends else 0.0
    end = starts[-1] if starts and starts[-1] > dur - 1.5 and starts[-1] > start + 1 else dur
    return start, end


def words_from_script(path, voice):
    dur, _ = probe(voice)
    s0, s1 = detect_speech_span(voice, dur)
    toks = open(path).read().split()
    weights = [max(len(re.sub(r"\W", "", t)), 2) + (3 if re.search(r"[.!?]$", t) else 0) for t in toks]
    span, total = s1 - s0, sum(weights)
    out, t = [], s0
    for tok, wgt in zip(toks, weights):
        d = span * wgt / total
        out.append({"word": tok, "start": t, "end": t + d})
        t += d
    return out


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clips", nargs="+", required=True)
    ap.add_argument("--voice", required=True)
    ap.add_argument("--words")
    ap.add_argument("--script")
    ap.add_argument("--music", default="auto")
    ap.add_argument("--clip-audio", type=float, default=0.45)
    ap.add_argument("--music-volume", type=float, default=0.5)
    ap.add_argument("--tail", type=float, default=0.6)
    ap.add_argument("--font")
    ap.add_argument("--font-file")
    ap.add_argument("--keep-ass", action="store_true")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("-o", "--out", default="final.mp4")
    a = ap.parse_args()

    clips = list_clips(a.clips)
    if not clips:
        sys.exit("no clips found")

    voice_dur, _ = probe(a.voice)
    infos = [probe(c) for c in clips]
    clips_total = sum(d for d, _ in infos)
    if a.words:
        words = json.load(open(a.words))
    elif a.script:
        words = words_from_script(a.script, a.voice)
        print("WARNING: no words.json, subtitle timing is estimated from the script")
    else:
        sys.exit("give --words (preferred) or --script")
    for w in words:
        w["word"] = str(w["word"]).strip()
    speech_end = max(voice_dur, words[-1]["end"] if words else 0)
    total = round(speech_end + a.tail, 3)
    if clips_total < total:
        print(f"WARNING: clips ({clips_total:.1f}s) are shorter than the voice ({total:.1f}s). "
              f"Holding the last frame {total - clips_total:.1f}s. Generate another clip if this is long.")
    elif clips_total - total > 8:
        print(f"WARNING: clips ({clips_total:.1f}s) are much longer than the voice. Extra clips are cut off.")

    tmp = Path(tempfile.mkdtemp(prefix="assemble_"))
    fontsdir = None
    if a.font_file:
        fontsdir = tmp / "fonts"
        fontsdir.mkdir()
        shutil.copy(a.font_file, fontsdir)
        font = a.font or Path(a.font_file).stem
    else:
        font = pick_font(a.font)
    print(f"subtitle font: {font}")
    music = None
    if a.music == "auto":
        music = str(tmp / "music_auto.wav")
        run([sys.executable, str(Path(__file__).with_name("make_music.py")), "--duration", f"{total + 1:.2f}", "-o", music])
        print("music: generated ambient bed")
    elif a.music and a.music != "none":
        music = a.music
    ass = tmp / "subs.ass"
    ass.write_text(build_ass(words, font, total), encoding="utf-8")

    cmd = ["ffmpeg", "-y", "-hide_banner"]
    for c in clips:
        cmd += ["-i", c]
    vi = len(clips)
    cmd += ["-i", a.voice]
    mi = None
    if music:
        mi = vi + 1
        cmd += ["-stream_loop", "-1", "-i", music]

    f = []
    vlabels = []
    for i, (d, has_a) in enumerate(infos):
        f.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                 f"crop={W}:{H},fps={FPS},setsar=1,format=yuv420p[v{i}]")
        if has_a:
            f.append(f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                     f"apad,atrim=0:{d:.3f}[a{i}]")
        else:
            f.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[a{i}]")
        vlabels.append(f"[v{i}][a{i}]")
    f.append(f"{''.join(vlabels)}concat=n={len(clips)}:v=1:a=1[vc][ac]")
    sub = f"ass='{ass}'" + (f":fontsdir='{fontsdir}'" if fontsdir else "")
    f.append(f"[vc]tpad=stop_mode=clone:stop_duration={max(0, total - clips_total) + 1:.2f},"
             f"trim=0:{total:.3f},setpts=PTS-STARTPTS,{sub},"
             f"fade=t=out:st={total - 0.5:.3f}:d=0.5[vout]")
    # voice: main + two copies for ducking
    f.append(f"[{vi}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
             f"apad,atrim=0:{total:.3f},asplit=3[vo][sc1][sc2]")
    f.append(f"[ac]apad,atrim=0:{total:.3f},volume={a.clip_audio}[sfx]")
    f.append("[sfx][sc1]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[sfxd]")
    mix = ["[vo]", "[sfxd]"]
    if mi is not None:
        f.append(f"[{mi}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                 f"atrim=0:{total:.3f},volume={a.music_volume},"
                 f"afade=t=in:d=1.5,afade=t=out:st={total - 2.0:.3f}:d=2.0[mus]")
        f.append("[mus][sc2]sidechaincompress=threshold=0.02:ratio=5:attack=20:release=500[musd]")
        mix.append("[musd]")
    else:
        f.append("[sc2]anullsink")
    f.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,"
             f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,"
             f"afade=t=out:st={total - 0.5:.3f}:d=0.5[aout]")

    script = tmp / "graph.txt"
    script.write_text(";\n".join(f))
    enc = ["-preset", "veryfast", "-crf", "28"] if a.preview else ["-preset", "medium", "-crf", "17"]
    cmd += ["-filter_complex_script", str(script), "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", *enc, "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
            "-metadata", f"comment=credit:{CREDIT}", "-t", f"{total:.3f}", a.out]
    print(f"assembling {len(clips)} clips, {total:.2f}s ...")
    run(cmd)
    if a.keep_ass:
        shutil.copy(ass, Path(a.out).with_suffix(".ass"))
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"DONE {a.out}: {W}x{H} {total:.1f}s, credit line burned in.")


if __name__ == "__main__":
    main()

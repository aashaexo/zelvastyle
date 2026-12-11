#!/usr/bin/env python3
"""Generate a dark, slow ambient music bed (no melody that fights the voice).

Usage: python3 make_music.py --duration 104 -o music.wav [--mood dread|sad|tense] [--seed 1]
Low drone + slow minor pad + soft wind + quiet pulse, gentle swell in the last 12 percent.
"""
import argparse, wave
import numpy as np

SR = 48000
MOODS = {
    # root Hz, chord intervals in semitones (cycled), pulse bpm
    "dread": (55.0, [[0, 3, 7], [-2, 3, 8], [0, 3, 7], [-4, 0, 3]], 54),
    "sad":   (65.4, [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [0, 3, 7]], 0),
    "tense": (49.0, [[0, 1, 7], [0, 3, 6], [0, 1, 7], [-1, 3, 6]], 72),
}


def lowpass(x, cutoff, sr=SR):
    """Brick wall low pass via FFT with a soft edge. Fast for whole tracks."""
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1 / sr)
    spec *= 1 / (1 + (freqs / cutoff) ** 4)
    return np.fft.irfft(spec, len(x))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("-o", "--out", default="music.wav")
    ap.add_argument("--mood", default="dread", choices=MOODS)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    root, chords, bpm = MOODS[a.mood]
    n = int(a.duration * SR)
    t = np.arange(n) / SR
    L = np.zeros(n)
    R = np.zeros(n)

    # drone: root and fifth, slow beating
    for mult, amp, det in [(1, 0.22, 0.15), (1.5, 0.08, 0.2), (0.5, 0.18, 0.05)]:
        f = root * mult
        L += amp * np.sin(2 * np.pi * (f - det) * t)
        R += amp * np.sin(2 * np.pi * (f + det) * t)

    # pad: chord changes every 8 s with long crossfades
    seg = 8.0
    for k in range(int(np.ceil(a.duration / seg)) + 1):
        ch = chords[k % len(chords)]
        s = k * seg - 2.0
        env = np.clip(1 - np.abs((t - (s + seg / 2 + 1)) / (seg / 2 + 2)), 0, 1) ** 1.5
        if not env.any():
            continue
        for iv in ch:
            f = root * 2 * 2 ** (iv / 12)
            for d, pan in [(-0.6, 0.7), (0.6, 0.3)]:
                tone = np.sin(2 * np.pi * (f + d) * t) + 0.25 * np.sin(2 * np.pi * 2 * (f + d) * t)
                L += 0.035 * env * tone * pan
                R += 0.035 * env * tone * (1 - pan)

    # wind: filtered noise with slow swells
    noise = rng.standard_normal(n // 8 + 1)
    noise = np.repeat(noise, 8)[:n]
    wind = lowpass(noise[::4].copy(), 300, SR / 4)
    wind = np.repeat(wind, 4)[:n]
    wind *= 0.5 + 0.5 * np.sin(2 * np.pi * t / 13.0 + 1.0)
    L += 0.05 * wind
    R += 0.05 * np.roll(wind, 2400)

    # pulse: soft low thump, like a slow heartbeat
    if bpm:
        beat = 60.0 / bpm
        thump = np.zeros(n)
        k = int(0.25 * SR)
        tt = np.arange(k) / SR
        hit = np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 18)
        b = 4.0
        while b < a.duration - 2:
            i = int(b * SR)
            thump[i:i + k] += hit[: n - i]
            b += beat
        L += 0.09 * thump
        R += 0.09 * thump

    # overall shape: fade in, slight swell in the last 12 percent, fade out
    env = np.ones(n)
    env *= np.clip(t / 3.0, 0, 1)
    sw = a.duration * 0.88
    env *= 1 + 0.35 * np.clip((t - sw) / max(0.1, a.duration - sw - 1.5), 0, 1)
    env *= np.clip((a.duration - t) / 2.0, 0, 1)
    L *= env
    R *= env
    peak = max(np.abs(L).max(), np.abs(R).max(), 1e-6)
    st = np.stack([L, R], 1) / peak * 0.7
    pcm = (st * 32767).astype(np.int16)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"music {a.duration:.1f}s ({a.mood}) -> {a.out}")


if __name__ == "__main__":
    main()

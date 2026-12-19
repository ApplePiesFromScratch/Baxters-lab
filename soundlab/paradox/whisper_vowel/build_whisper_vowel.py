#!/usr/bin/env python3
"""Build the whisper-vowel listening WAV (Paradox Treasures Ep 2).

Cut (per SEAL.md, sealed 9379311): sr=44100, source-filter synthesis.
Sources: P = pulse train 110 Hz, N = seeded white noise.
Filters: cascaded two-pole resonators, formants A/I/U, BW 130/160/200.
Segments 0.7 s, 20 ms fades, RMS-normalized, 16-bit WAV + manifest.

Listening layout (0.25 s silence between):
  1-3. voiced a, i, u      (pitch and vowel both present)
  4-6. whispered a, i, u   (vowel present, pitch absent — the paradox)
  7.   whispered a-i-u     (the same three, back to back, 0.45 s each)
  8.   flattened noise     (plant: loudness kept, envelope gone)
  9.   detuned whisper     (plant: /a/ formants x1.45)
"""
import json
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 44100
F0 = 110.0
SEG_S = 0.7
GAP_S = 0.25
SEED = 20261217

FORMANTS = {
    "a": [(730.0, 130.0), (1090.0, 160.0), (2440.0, 200.0)],
    "i": [(270.0, 130.0), (2290.0, 160.0), (3010.0, 200.0)],
    "u": [(300.0, 130.0), (870.0, 160.0), (2240.0, 200.0)],
}


def resonator(x, freq, bw):
    """Two-pole resonator: y = x + 2r cos(theta) y1 - r^2 y2."""
    r = np.exp(-np.pi * bw / SR)
    theta = 2 * np.pi * freq / SR
    b = 2 * r * np.cos(theta)
    c = r * r
    y = np.zeros_like(x)
    y1 = 0.0
    y2 = 0.0
    for n in range(len(x)):
        v = x[n] + b * y1 - c * y2
        y[n] = v
        y2 = y1
        y1 = v
    return y


def apply_filter(x, formants):
    y = x
    for f, bw in formants:
        y = resonator(y, f, bw)
    return y


def pulse_source(dur):
    n = int(SR * dur)
    x = np.zeros(n)
    period = int(round(SR / F0))
    x[::period] = 1.0
    # mild glottal tilt: one-pole lowpass so harmonics roll off
    y = np.zeros(n)
    a = 0.72
    acc = 0.0
    for i in range(n):
        acc = a * acc + (1 - a) * x[i]
        y[i] = acc
    return y


def noise_source(dur, rng):
    return rng.standard_normal(int(SR * dur))


def finish(y):
    """RMS-normalize and apply 20 ms raised-cosine fades."""
    rms = np.sqrt(np.mean(y ** 2))
    if rms > 0:
        y = y / rms * 0.25
    fade = int(SR * 0.02)
    env = np.ones_like(y)
    ramp = 0.5 - 0.5 * np.cos(np.pi * np.arange(fade) / fade)
    env[:fade] = ramp
    env[-fade:] = ramp[::-1]
    return y * env


def segment(source, vowel, dur=SEG_S, rng=None, scale=1.0):
    if source == "P":
        x = pulse_source(dur)
    else:
        x = noise_source(dur, rng)
    if vowel is None:  # flattened plant: no filter
        return finish(x)
    formants = [(f * scale, bw) for f, bw in FORMANTS[vowel]]
    return finish(apply_filter(x, formants))


def main():
    rng = np.random.default_rng(SEED)
    segments = []  # (label, source, vowel, samples)
    for v in "aiu":
        segments.append((f"voiced_{v}", "P", v, segment("P", v)))
    for v in "aiu":
        segments.append((f"whispered_{v}", "N", v, segment("N", v, rng=rng)))
    trio = np.concatenate([segment("N", v, dur=0.45, rng=rng) for v in "aiu"])
    segments.append(("whispered_trio", "N", "aiu", trio))
    segments.append(("plant_flat", "N", None, segment("N", None, rng=rng)))
    segments.append(("plant_detune_a", "N", "a",
                     segment("N", "a", rng=rng, scale=1.45)))
    # Restated plant (b') per SEAL amendment e7d6d94: non-vowel formants
    wrong = [(450.0, 130.0), (1700.0, 160.0), (2600.0, 200.0)]
    segments.append(("plant_wrongvowel", "N", None,
                     finish(apply_filter(noise_source(SEG_S, rng), wrong))))

    gap = np.zeros(int(SR * GAP_S))
    pieces, manifest, pos = [], [], 0
    for label, source, vowel, y in segments:
        pieces.append(y)
        manifest.append({"label": label, "source": source, "vowel": vowel,
                         "start": pos, "end": pos + len(y)})
        pos += len(y)
        pieces.append(gap)
        pos += len(gap)
    audio = np.concatenate(pieces)
    peak = np.max(np.abs(audio))
    if peak > 0.95:
        audio = audio / peak * 0.95
    pcm = (audio * 32767).astype(np.int16)
    wav_path = HERE / "whisper_vowel.wav"
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    (HERE / "manifest.json").write_text(json.dumps(
        {"sr": SR, "f0": F0, "seed": SEED, "frames": len(pcm),
         "segments": manifest}, indent=1))
    print(f"wrote {wav_path} frames={len(pcm)} segments={len(manifest)}")


if __name__ == "__main__":
    main()

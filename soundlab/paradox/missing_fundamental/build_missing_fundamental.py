#!/usr/bin/env python3
"""Build the missing-fundamental listening WAV and spectrum plot.

Cut (per SEAL.md): sr=44100, f0 in {110,130.81,164.81,220},
full harmonics {1..6}, missing {2..6}, amplitude 1/k,
20 ms raised-cosine fades, 16-bit WAV.

Listening layout (each tone 1.1 s, 0.25 s silence between):
  1. full 110            (the note with its component present)
  2. missing 110         (same rate, component absent)
  3-6. missing melody    110, 130.81, 164.81, 220 (missing only)
  7-10. full melody      same four notes, full harmonics
"""
import json
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 44100
F0S = [110.00, 130.81, 164.81, 220.00]
TONE_S = 1.1
GAP_S = 0.25


def tone(f0, harmonics, dur=TONE_S):
    t = np.arange(int(SR * dur)) / SR
    y = np.zeros_like(t)
    for k in harmonics:
        y += (1.0 / k) * np.sin(2 * np.pi * k * f0 * t)
    fade = int(SR * 0.02)
    env = np.ones_like(y)
    ramp = 0.5 - 0.5 * np.cos(np.pi * np.arange(fade) / fade)
    env[:fade] = ramp
    env[-fade:] = ramp[::-1]
    return y * env


def main():
    segments = []  # (label, f0, kind, samples)
    segments.append(("full_110", 110.00, "full", tone(110.00, [1, 2, 3, 4, 5, 6])))
    segments.append(("missing_110", 110.00, "missing", tone(110.00, [2, 3, 4, 5, 6])))
    for f0 in F0S:
        segments.append((f"missing_{f0:g}", f0, "missing", tone(f0, [2, 3, 4, 5, 6])))
    for f0 in F0S:
        segments.append((f"full_{f0:g}", f0, "full", tone(f0, [1, 2, 3, 4, 5, 6])))

    gap = np.zeros(int(SR * GAP_S))
    pieces = []
    manifest = []
    pos = 0
    for label, f0, kind, y in segments:
        pieces.append(y)
        manifest.append({"label": label, "f0": f0, "kind": kind,
                         "start": pos, "end": pos + len(y)})
        pos += len(y)
        pieces.append(gap)
        pos += len(gap)
    audio = np.concatenate(pieces)
    audio = 0.7 * audio / np.max(np.abs(audio))

    wav_path = HERE / "missing_fundamental.wav"
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((audio * 32767).astype(np.int16).tobytes())
    (HERE / "manifest.json").write_text(json.dumps(
        {"sr": SR, "segments": manifest}, indent=2))
    print(f"wrote {wav_path} samples={len(audio)} segments={len(manifest)}")

    # Spectrum plot: full vs missing at 110 Hz, steady 1 s cut.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def spectrum(y):
        seg = y[int(SR * 0.05):int(SR * 1.05)]
        win = np.hanning(len(seg))
        mag = np.abs(np.fft.rfft(seg * win))
        freqs = np.fft.rfftfreq(len(seg), 1 / SR)
        return freqs, mag / mag.max()

    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    for ax, (label, f0, kind, y) in zip(axes, segments[:2]):
        freqs, mag = spectrum(y)
        m = freqs <= 750
        ax.plot(freqs[m], mag[m], lw=1.2, color="#2456a6")
        ax.axvline(110, color="#c0392b", ls="--", lw=1.4)
        ax.annotate("f0 = 110 Hz", xy=(110, 0.92), xytext=(128, 0.92),
                    color="#c0392b", fontsize=10)
        ax.set_ylim(0, 1.08)
        ax.set_ylabel("normalized magnitude")
        ax.set_title("full harmonics {1..6} x 110 Hz" if kind == "full"
                     else "missing harmonics {2..6} x 110 Hz — no component at f0")
        ax.grid(alpha=0.3)
    axes[1].set_xlabel("frequency (Hz)")
    fig.tight_layout()
    png = HERE / "spectrum_full_vs_missing.png"
    fig.savefig(png, dpi=160)
    print(f"wrote {png}")


if __name__ == "__main__":
    main()

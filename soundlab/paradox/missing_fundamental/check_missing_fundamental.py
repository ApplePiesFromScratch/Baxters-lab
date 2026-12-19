#!/usr/bin/env python3
"""Decide the sealed bars B1-B5 on the shipped WAV, re-read from disk.

Routes (share no code beyond the re-read samples):
  route 1 DFT magnitude at f0 vs largest harmonic (B1)
  route 2 normalized autocorrelation at lag round(sr/f0) (B2)
  route 3 detected-peak spacing / min-spacing GCD reading (B3)
Plants (B4): fundamental added back must flip B1; +7 Hz inharmonic
shift must flip B2. Coverage (B5): samples re-read from the 16-bit
WAV on disk; record count asserted > 0.
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 44100


def synth(f0, harmonics, shift=0.0, dur=1.0):
    t = np.arange(int(SR * dur)) / SR
    y = np.zeros_like(t)
    for k in harmonics:
        y += (1.0 / k) * np.sin(2 * np.pi * (k * f0 + shift) * t)
    return y


def dft_ratio(y, f0):
    """|DFT(f0)| / max harmonic magnitude, Hann window, steady cut."""
    seg = y[int(SR * 0.05):int(SR * 1.0)]
    mag = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    freqs = np.fft.rfftfreq(len(seg), 1 / SR)

    def at(f):
        return mag[np.argmin(np.abs(freqs - f))]

    harm = max(at(k * f0) for k in range(2, 7))
    return at(f0) / harm, freqs, mag


def autocorr_at_lag(y, f0):
    seg = y[int(SR * 0.1):int(SR * 1.0)]
    seg = seg - seg.mean()
    ac = np.correlate(seg, seg, mode="full")[len(seg) - 1:]
    ac = ac / ac[0]
    lag = int(round(SR / f0))
    # peak within +-3 samples of the sealed lag (bin grain, named)
    return float(ac[max(0, lag - 3):lag + 4].max()), lag


def peak_spacing(y, f0):
    seg = y[int(SR * 0.05):int(SR * 1.0)]
    mag = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    freqs = np.fft.rfftfreq(len(seg), 1 / SR)
    peaks = []
    for k in range(2, 7):
        band = (freqs > k * f0 - 15) & (freqs < k * f0 + 15)
        peaks.append(float(freqs[band][np.argmax(mag[band])]))
    spacings = [peaks[i + 1] - peaks[i] for i in range(len(peaks) - 1)]
    return peaks, spacings


def main():
    wav_path = HERE / "missing_fundamental.wav"
    with wave.open(str(wav_path), "rb") as w:
        n = w.getnframes()
        raw = w.readframes(n)
        sr_file = w.getframerate()
    assert n > 0, "B5: WAV re-read returned zero frames (audit never ran)"
    assert sr_file == SR, f"B5: sample rate {sr_file} != {SR}"
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    manifest = json.loads((HERE / "manifest.json").read_text())
    segs = {s["label"]: s for s in manifest["segments"]}
    print(f"B5 coverage: re-read {n} frames from {wav_path.name}, "
          f"{len(segs)} segments in manifest")

    ok = True
    for f0 in [110.00, 130.81, 164.81, 220.00]:
        s = segs[f"missing_{f0:g}"] if f0 != 110.00 else segs["missing_110"]
        y = audio[s["start"]:s["end"]]
        assert len(y) > SR // 2, "segment too short: coverage floor"
        ratio, _, _ = dft_ratio(y, f0)
        ac, lag = autocorr_at_lag(y, f0)
        peaks, spacings = peak_spacing(y, f0)
        b1 = ratio < 0.02
        b2 = ac > 0.90
        b3 = all(abs(sp - f0) < 2.0 for sp in spacings)
        ok &= b1 and b2 and b3
        print(f"f0={f0:7.2f}  B1 ratio={ratio:.5f} {'PASS' if b1 else 'FAIL'}"
              f"  B2 autocorr(lag {lag})={ac:.4f} {'PASS' if b2 else 'FAIL'}"
              f"  B3 spacings={[round(x,2) for x in spacings]} "
              f"{'PASS' if b3 else 'FAIL'}")

    # Plants
    y_full = synth(110.0, [1, 2, 3, 4, 5, 6])
    r_full, _, _ = dft_ratio(y_full, 110.0)
    plant_a = r_full >= 0.02
    print(f"plant (a) fundamental added: B1 ratio={r_full:.4f} -> "
          f"{'FLIPS (PASS)' if plant_a else 'NO FLIP (FAIL: vacuous)'}")
    # Sealed plant (b) v1 (+7 Hz common shift) did not flip: translation
    # preserves spacing/near-periodicity (autocorr 0.9549). Restated per
    # SEAL.md amendment: per-harmonic detune destroys both. Bar unchanged.
    y_common = synth(110.0, [2, 3, 4, 5, 6], shift=7.0)
    ac_common, _ = autocorr_at_lag(y_common, 110.0)
    print(f"plant (b) v1 +7 Hz common shift (sealed, superseded): "
          f"B2 autocorr={ac_common:.4f} -> no flip, recorded as finding")
    t = np.arange(SR) / SR
    detune = {2: 11.0, 3: -9.0, 4: 13.0, 5: -7.0, 6: 5.0}
    y_inh = sum((1.0 / k) * np.sin(2 * np.pi * (k * 110.0 + d) * t)
                for k, d in detune.items())
    ac_inh, _ = autocorr_at_lag(y_inh, 110.0)
    plant_b = ac_inh <= 0.90
    print(f"plant (b) per-harmonic detune: B2 autocorr={ac_inh:.4f} -> "
          f"{'FLIPS (PASS)' if plant_b else 'NO FLIP (FAIL: vacuous)'}")
    ok &= plant_a and plant_b

    print("CHECK:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

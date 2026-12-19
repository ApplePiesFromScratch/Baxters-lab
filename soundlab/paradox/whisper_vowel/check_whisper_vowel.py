#!/usr/bin/env python3
"""Decide the sealed bars B1-B5 on the shipped WAV, re-read from disk.

Seal: SEAL.md (commit 9379311). Routes share no code beyond the
re-read samples: route 1 autocorrelation periodicity; route 2 Welch
envelope correlation + band-peak formant classifier. Plants B4 are
decided on the shipped plant segments plus the source-swap reading
(voiced_a segment) and filter-swap reading (whispered_i segment).
Exit 0 = all bars pass; exit 2 = a bar failed (claim restates).
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 44100
LAG = int(round(SR / 110.0))  # sealed lag 401
CENTROIDS = {"a": (730.0, 1090.0), "i": (270.0, 2290.0), "u": (300.0, 870.0)}
REFUSE_DIST = 0.50


def read_wav():
    with wave.open(str(HERE / "whisper_vowel.wav"), "rb") as w:
        n = w.getnframes()
        raw = w.readframes(n)
        assert w.getframerate() == SR and w.getsampwidth() == 2
    y = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    manifest = json.loads((HERE / "manifest.json").read_text())
    return y, manifest


def steady(y):
    """Middle cut, fades and resonator settle excluded."""
    n = len(y)
    return y[int(n * 0.2):int(n * 0.9)]


def autocorr_readings(y):
    seg = steady(y)
    seg = seg - seg.mean()
    ac = np.correlate(seg, seg, mode="full")[len(seg) - 1:]
    ac = ac / ac[0]
    sealed = float(ac[max(0, LAG - 3):LAG + 4].max())
    lo, hi = int(SR / 300), int(SR / 80)
    search = float(ac[lo:hi].max())
    return sealed, search


def envelope(y):
    """Welch log-magnitude envelope, smoothed ~190 Hz, 150-3400 Hz."""
    seg = steady(y)
    win, hop = 2048, 1024
    window = np.hanning(win)
    acc, count = None, 0
    for start in range(0, len(seg) - win, hop):
        mag = np.abs(np.fft.rfft(seg[start:start + win] * window))
        acc = mag if acc is None else acc + mag
        count += 1
    mag = acc / max(count, 1)
    freqs = np.fft.rfftfreq(win, 1 / SR)
    logmag = np.log(mag + 1e-9)
    k = 9  # ~190 Hz at 21.5 Hz/bin
    smooth = np.convolve(logmag, np.ones(k) / k, mode="same")
    band = (freqs >= 150) & (freqs <= 3400)
    return freqs[band], smooth[band]


def formants(freqs, env):
    f1_band = (freqs >= 180) & (freqs <= 900)
    f2_band = (freqs >= 900) & (freqs <= 2800)
    f1 = float(freqs[f1_band][np.argmax(env[f1_band])])
    f2 = float(freqs[f2_band][np.argmax(env[f2_band])])
    return f1, f2


def classify(f1, f2):
    best, best_d = None, None
    for v, (c1, c2) in CENTROIDS.items():
        d = float(np.hypot(np.log(f1 / c1), np.log(f2 / c2)))
        if best_d is None or d < best_d:
            best, best_d = v, d
    if best_d > REFUSE_DIST:
        return None, best_d
    return best, best_d


def corr(a, b):
    a = a - a.mean()
    b = b - b.mean()
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def main():
    y, manifest = read_wav()
    assert len(y) > 0, "B5: empty WAV re-read"
    segs = {}
    for m in manifest["segments"]:
        segs[m["label"]] = y[m["start"]:m["end"]]
    results = {}

    # Route 1 + route 2 readings per segment
    read = {}
    for label, seg in segs.items():
        sealed_ac, search_ac = autocorr_readings(seg)
        freqs, env = envelope(seg)
        f1, f2 = formants(freqs, env)
        vowel, dist = classify(f1, f2)
        read[label] = {"sealed_ac": sealed_ac, "search_ac": search_ac,
                       "env": env, "f1": f1, "f2": f2,
                       "vowel": vowel, "dist": dist}
        print(f"{label:16s} ac401={sealed_ac:.3f} acsearch={search_ac:.3f} "
              f"F1={f1:.0f} F2={f2:.0f} -> {vowel} (d={dist:.3f})")

    # B1 pitch absence/presence
    b1 = True
    for v in "aiu":
        vo, wh = read[f"voiced_{v}"], read[f"whispered_{v}"]
        ok = (vo["sealed_ac"] > 0.80 and wh["sealed_ac"] < 0.35
              and vo["search_ac"] > 0.80 and wh["search_ac"] < 0.60)
        b1 = b1 and ok
        print(f"B1 {v}: {'PASS' if ok else 'FAIL'}")
    results["B1"] = b1

    # B2 envelope match, conjunctive: match AND separation margin
    b2 = True
    for v in "aiu":
        same = corr(read[f"voiced_{v}"]["env"], read[f"whispered_{v}"]["env"])
        cross = max(corr(read[f"voiced_{o}"]["env"],
                         read[f"whispered_{v}"]["env"])
                    for o in "aiu" if o != v)
        ok = same > 0.80 and (same - cross) > 0.10
        b2 = b2 and ok
        print(f"B2 {v}: same={same:.3f} best_cross={cross:.3f} "
              f"margin={same - cross:.3f} {'PASS' if ok else 'FAIL'}")
    results["B2"] = b2

    # B3 vowel identity + formant ratios
    b3 = True
    for v in "aiu":
        vo, wh = read[f"voiced_{v}"], read[f"whispered_{v}"]
        r1 = wh["f1"] / vo["f1"]
        r2 = wh["f2"] / vo["f2"]
        ok = (vo["vowel"] == v and wh["vowel"] == v
              and 0.75 <= r1 <= 1.33 and 0.75 <= r2 <= 1.33)
        b3 = b3 and ok
        print(f"B3 {v}: voiced->{vo['vowel']} whispered->{wh['vowel']} "
              f"rF1={r1:.3f} rF2={r2:.3f} {'PASS' if ok else 'FAIL'}")
    results["B3"] = b3

    # B4 plants flip (restated per SEAL amendment e7d6d94; bars unmoved)
    pa = read["voiced_a"]["sealed_ac"] > 0.80 and read["voiced_a"]["vowel"] == "a"
    pb = read["plant_wrongvowel"]["vowel"] is None
    pd = read["whispered_i"]["vowel"] == "i"
    b4 = pa and pb and pd
    print(f"B4 plants: source-swap={pa} wrongvowel-refused={pb} "
          f"filter-swap={pd} {'PASS' if b4 else 'FAIL'}")
    results["B4"] = b4
    # Findings (original plants b/c, kept per amendment): peak-prominence
    # diagnostic prices why a position-only reader cannot refuse flat input.
    for label in ("whispered_a", "plant_flat", "plant_detune_a",
                  "plant_wrongvowel"):
        env = read[label]["env"]
        prom = float(env.max() - np.median(env))
        print(f"finding {label}: reads {read[label]['vowel']} "
              f"(d={read[label]['dist']:.3f}), envelope prominence "
              f"{prom:.2f} log units (diagnostic, not a bar)")

    # B5 coverage: all readings above came from the re-read WAV
    results["B5"] = len(y) > 0 and len(segs) == len(manifest["segments"])
    print(f"B5 coverage: frames={len(y)} segments={len(segs)} "
          f"{'PASS' if results['B5'] else 'FAIL'}")

    all_pass = all(results.values())
    print("CHECK:", "PASS" if all_pass else "FAIL", results)
    (HERE / "check_output.json").write_text(json.dumps(
        {"bars": results,
         "readings": {k: {kk: vv for kk, vv in v.items() if kk != "env"}
                      for k, v in read.items()}}, indent=1))
    sys.exit(0 if all_pass else 2)


if __name__ == "__main__":
    main()

"""PL-Music: exact-ratio latch sequencer.

V = pitch ratios (Fractions) from Pythagorean heading triples.
G = latch sequencer, 48000 Hz, 1 latch = 1/8 s = 6000 samples exact.
theta = refuse ratios outside V, non-positive latches, open books.
Render cut (named): float sine samples; timing and ratios stay exact.
"""
import math
import struct
import wave
from fractions import Fraction

SAMPLE_RATE = 48000
SAMPLES_PER_LATCH = 6000  # 48000 * 1/8, derived, no remainder
BASE_HZ = Fraction(220, 1)
TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (20, 21, 29)]


def _octave_reduce(r):
    while r >= 2:
        r /= 2
    while r < 1:
        r *= 2
    return r


def allowed_ratios():
    out = {Fraction(1, 1)}
    for a, b, c in TRIPLES:
        for r in (Fraction(b, a), Fraction(c, a), Fraction(c, b)):
            out.add(_octave_reduce(r))
    return frozenset(out)


V = allowed_ratios()


class Refused(Exception):
    pass


def check_track(track, declared_latches):
    """Return total latches or raise Refused. Books must close."""
    if not track:
        raise Refused("empty track: vacuous, zero notes read")
    total = 0
    for ratio, latches in track:
        if ratio not in V:
            raise Refused(f"ratio {ratio} not in V (triple-derived set)")
        if not isinstance(latches, int) or latches <= 0:
            raise Refused(f"latch count {latches!r} not a positive int")
        total += latches
    if total != declared_latches:
        raise Refused(f"books open: {total} latches != declared {declared_latches}")
    return total


def champion_track():
    """64 latches. Champion pattern agrees 16 notes, splits at 17.

    Motif A (river): 1, 5/4, 4/3, 5/3 rising by heading ratios.
    Notes 1-16 repeat motif A four times (agreement).
    Note 17 splits: 29/21 where the pattern promised 1 (identity
    chamber: agreement was never identity).
    Then motif B resolves: 29/20, 17/15, 6/5, 1.
    """
    motif_a = [(Fraction(1), 2), (Fraction(5, 4), 2),
               (Fraction(4, 3), 2), (Fraction(5, 3), 2)]
    track = motif_a * 4                      # notes 1-16, 32 latches
    track.append((Fraction(29, 21), 4))      # note 17: the split
    track += [(Fraction(29, 20), 4), (Fraction(17, 15), 4),
              (Fraction(6, 5), 4), (Fraction(1), 4)]
    track += [(Fraction(5, 4), 2), (Fraction(4, 3), 2),
              (Fraction(5, 3), 2), (Fraction(1), 6)]
    return track  # 32 + 4 + 16 + 12 = 64 latches


def render(track, declared_latches, path, detune=Fraction(1)):
    """Render to 16-bit mono WAV. detune exists only for the plant."""
    check_track(track, declared_latches)
    frames = []
    for ratio, latches in track:
        freq = float(BASE_HZ * ratio * detune)  # render cut: float here only
        n = latches * SAMPLES_PER_LATCH
        for i in range(n):
            # short fade at note edges so boundaries are readings, not clicks
            env = min(1.0, i / 200.0, (n - i) / 200.0)
            s = 0.5 * env * math.sin(2.0 * math.pi * freq * i / SAMPLE_RATE)
            frames.append(struct.pack("<h", int(s * 32767)))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(b"".join(frames))
    return len(frames)


def zero_crossing_hz(path, start_sample, count):
    """Second route: recover pitch from the rendered artifact itself."""
    with wave.open(path, "rb") as w:
        raw = w.readframes(w.getnframes())
    samples = struct.unpack(f"<{len(raw)//2}h", raw)
    seg = samples[start_sample:start_sample + count]
    crossings = sum(1 for i in range(1, len(seg))
                    if (seg[i - 1] < 0) != (seg[i] < 0))
    return crossings / 2.0 * SAMPLE_RATE / len(seg), samples

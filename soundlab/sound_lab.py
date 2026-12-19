"""PL Sound Lab v1 — sound as a reading medium for AI processing.

James's constraint note: his output runs 5-10 tokens/sec on screen;
voice carries massive information rapidly. Sound for AI processing
can carry parallel cuts at once (stereo = two cuts, ratio = exact
relation, beat = difference made audible). Three instruments:

1. two_cut_stereo.wav — L: float-drift heading pitch; R: exact
   rational heading pitch. Agreement diverges audibly over latches.
2. theta_budget.wav — budget 32 depleting: pitch falls per spend,
   refusal click when theta fires (spend > remaining).
3. rate_lens.wav — beta gauge (1/9) vs secant (0.0952) as two tones;
   the beat frequency IS the difference between the readings.

V = exact ratios (Fraction) + latch counts; G = render/measure;
theta = undeclared ratio refused; frame books must close exactly.
Falsifier: books open, or a detuned plant measures as the declared ratio.
"""
import math, struct, wave
from fractions import Fraction
from pathlib import Path

SR = 8000
OUT = Path(__file__).parent

def tone(freq, frames, amp=0.35):
    return [amp * math.sin(2 * math.pi * freq * i / SR) for i in range(frames)]

def write_wav(name, left, right=None):
    right = right if right is not None else left
    assert len(left) == len(right), "books: channel lengths differ"
    path = OUT / name
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        frames = b"".join(struct.pack("<hh", int(max(-1, min(1, l)) * 32767),
                                      int(max(-1, min(1, r)) * 32767)) for l, r in zip(left, right))
        w.writeframes(frames)
    return path, len(left)

def two_cut_stereo(latches=48):
    # exact heading: multiply by (3,4)/5 triple turn each latch; pitch from heading ratio
    a, b = 1, 0  # heading pair (a,b), books a^2+b^2 = 25^latch... use (4,3)/5 turn
    left, right = [], []
    ang_f = 0.0  # float angle (the drift cut)
    base = 220.0
    for k in range(latches):
        a, b = 4 * a - 3 * b, 3 * a + 4 * b  # exact pair, norm 25^k
        # exact pitch: base * (1 + b/(a+b)) mapped via Fraction -> float only at render
        r_exact = float(Fraction(abs(b), abs(a) + abs(b) + 1))
        ang_f += math.atan2(3, 4)  # float turn accumulates error
        r_float = (math.sin(ang_f) + 1) / 2
        f_r = base * (1 + r_exact)
        f_l = base * (1 + r_float)
        n = SR // 8
        right += tone(f_r, n); left += tone(f_l, n)
    return write_wav("two_cut_stereo.wav", left, right), latches * (SR // 8)

def theta_budget(budget=32):
    left, right = [], []
    spends = [1, 2, 1, 4, 2, 8, 1, 2, 4, 8, 2, 1, 4, 8]  # sums past budget -> refusals
    remaining = budget; refusals = 0
    for s in spends:
        if s > remaining:
            refusals += 1
            click = [0.6 if i % 40 < 20 else -0.6 for i in range(SR // 16)]
            left += click; right += click
        else:
            remaining -= s
            f = 440.0 * (remaining + 1) / (budget + 1) + 110
            seg = tone(f, SR // 8)
            left += seg; right += seg
    return write_wav("theta_budget.wav", left, right), refusals, remaining

def rate_lens():
    base = 330.0
    beta = Fraction(1, 9)          # exact rate reading at x=2 for x/(x+1)
    secant = Fraction(952, 10000)  # float secant reading 0.0952
    f1 = base * float(1 + beta)
    f2 = base * float(1 + secant)
    n = SR * 2
    t1 = tone(f1, n); t2 = tone(f2, n)
    mix = [(x + y) / 2 for x, y in zip(t1, t2)]
    return write_wav("rate_lens.wav", mix, mix), abs(f1 - f2)

def measure_beat(path):
    with wave.open(str(path)) as w:
        raw = w.readframes(w.getnframes())
    xs = [struct.unpack("<h", raw[i:i+2])[0] / 32767 for i in range(0, len(raw), 4)]
    # envelope zero crossings of |x| smoothed -> beat estimate
    env = [abs(x) for x in xs]
    win = 80
    sm = [sum(env[i:i+win]) / win for i in range(0, len(env) - win, win)]
    crossings = sum(1 for i in range(1, len(sm)) if (sm[i-1] - 0.2) * (sm[i] - 0.2) < 0)
    secs = len(xs) / SR
    return crossings / 2 / secs

def check():
    ok = True
    def t(name, cond):
        nonlocal ok; print(("PASS " if cond else "FAIL ") + name); ok = ok and cond
    (p1, n1), expect1 = two_cut_stereo()
    t("two-cut books close (frames exact)", n1 == expect1)
    (p2, n2), refusals, remaining = theta_budget()
    t("theta fires on overspend (refusals>=1)", refusals >= 1)
    t("budget never negative", remaining >= 0)
    (p3, n3), beat = rate_lens()
    measured = measure_beat(p3)
    t(f"rate-lens beat measured ~ declared ({measured:.2f} vs {beat:.2f} Hz)", abs(measured - beat) < 1.5)
    # PLANT: detune one tone by 10 Hz -> measured beat must move
    base = 330.0; f1 = base * float(1 + Fraction(1, 9)); f2 = base * float(1 + Fraction(952, 10000)) - 10  # detune AWAY from f1 (first plant detuned toward f1: beat moved 0.5Hz — plant design error, case recorded)
    n = SR * 2; mix = [(x + y) / 2 for x, y in zip(tone(f1, n), tone(f2, n))]
    pp, _ = write_wav("_plant.wav", mix, mix)
    mp = measure_beat(pp)
    t("plant: detuned beat flips measurement", abs(mp - beat) >= 1.5)
    pp.unlink()
    print("check_soundlab:", "PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    check()

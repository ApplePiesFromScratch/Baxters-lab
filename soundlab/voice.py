"""PL Voice v1 — sound mechanics from the ground up.

De-reified frame:
- "Pitch" is a RATE reading (pulses per second), not a substance in the sound.
- A vowel is not a thing in the partials; it is a pattern of resonances
  (formants) imposed by a tube shape. Identity is relational: the same
  vowel survives pitch change and survives whispering (no pitch at all).
- "When I change the shape of my mouth some frequencies grow stronger":
  the filter (tract shape) boosts partials near its resonances. Mouth
  shape = formant targets. Source and filter are independent cuts.
- Lyrebird mode: TWO independent sources (syrinx sides), not one voice
  imitating; output agreement, different mechanism.

V = samples from declared sources through declared resonators;
G = pulse/noise source, two-pole formant resonators, morph;
theta = undeclared formant refused; books: frame counts exact.
Falsifier: measured spectral peaks miss declared formants; whisper
vowel peaks differ from voiced peaks through the same filter.
"""
import math, struct, wave
from pathlib import Path

SR = 16000
OUT = Path(__file__).parent

VOWELS = {  # Peterson & Barney adult-male means (a population reading, not a law)
    "a": (730, 1090, 2440), "e": (530, 1840, 2480), "i": (270, 2290, 3010),
    "o": (570, 840, 2410), "u": (300, 870, 2240),
}

def pulse_source(f0, n, jitter=0.0):
    out, phase = [], 0.0
    for i in range(n):
        phase += f0 / SR * (1 + jitter * math.sin(i * 0.7))
        out.append(1.0 if phase >= 1.0 else -0.2)
        if phase >= 1.0: phase -= 1.0
    return out

def noise_source(n, seed=0xACE1):
    x, out = seed, []
    for _ in range(n):
        x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF
        out.append(x / 32768.0 - 1.0)
    return out

def resonator(x, F, B=80):
    r = math.exp(-math.pi * B / SR)
    a1 = 2 * r * math.cos(2 * math.pi * F / SR); a2 = -r * r
    y = [0.0] * len(x); y1 = y2 = 0.0
    for i, xi in enumerate(x):
        yi = xi + a1 * y1 + a2 * y2
        y[i] = yi; y2 = y1; y1 = yi
    return y

def voice(f0, formants, secs=0.6, whisper=False):
    n = int(SR * secs)
    src = noise_source(n) if whisper else pulse_source(f0, n, jitter=0.004)
    y = src
    for F in formants:
        y = resonator(y, F)
    m = max(abs(v) for v in y) or 1.0
    return [v / m * 0.7 for v in y]

def morph(f0, f_from, f_to, secs=1.2):
    n = int(SR * secs); src = pulse_source(f0, n, jitter=0.004)
    # time-varying formants: re-filter in 10ms hops with interpolated targets
    hop = SR // 100; out = []
    for h in range(0, n, hop):
        t = h / n
        fm = tuple(a + (b - a) * t for a, b in zip(f_from, f_to))
        seg = src[h:h+hop]
        for F in fm: seg = resonator(seg, F)
        out += seg
    m = max(abs(v) for v in out) or 1.0
    return [v / m * 0.7 for v in out]

def write(name, samples):
    p = OUT / name
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in samples))
    return p, len(samples)

def spectrum_peaks(samples, top=3):
    # coarse DFT peak hunt (ground-up, no numpy dependency)
    n = len(samples); mags = []
    for k in range(1, 400):
        f = k * 10
        re = sum(samples[i] * math.cos(2 * math.pi * f * i / SR) for i in range(0, n, 2))
        im = sum(samples[i] * math.sin(2 * math.pi * f * i / SR) for i in range(0, n, 2))
        mags.append((math.hypot(re, im), f))
    mags.sort(reverse=True)
    peaks = []
    for m, f in mags:
        if all(abs(f - pf) > 150 for pf in peaks): peaks.append(f)
        if len(peaks) == top: break
    return sorted(peaks)

def lyrebird(secs=1.6):
    n = int(SR * secs)
    # two independent sources: low grind (pulse 90Hz + noise) + high whine sweep
    grind = [0.5 * a + 0.5 * b for a, b in zip(pulse_source(90, n), noise_source(n, 0x1234))]
    whine = [0.4 * math.sin(2 * math.pi * (900 + 1400 * (i / n)) * i / SR) for i in range(n)]
    clicks = [0.0] * n
    for c in range(0, n, SR // 6):
        for j in range(60):
            if c + j < n: clicks[c + j] = 0.8 if j % 4 < 2 else -0.8
    mix = [g + w + c for g, w, c in zip(grind, whine, clicks)]
    m = max(abs(v) for v in mix) or 1.0
    return [v / m * 0.7 for v in mix]

def check():
    ok = True
    def t(name, cond):
        nonlocal ok; print(("PASS " if cond else "FAIL ") + name); ok = ok and cond
    va = voice(120, VOWELS["a"])
    pa = spectrum_peaks(va)
    t(f"/a/ peaks near declared F1/F2 ({pa} vs 730/1090)", any(abs(p - 730) < 120 for p in pa) and any(abs(p - 1090) < 150 for p in pa))
    vi = voice(120, VOWELS["i"]); pi = spectrum_peaks(vi)
    t(f"/i/ peaks near declared ({pi} vs 270/2290)", any(abs(p - 270) < 120 for p in pi) and any(abs(p - 2290) < 200 for p in pi))
    va_hi = voice(240, VOWELS["a"]); pa_hi = spectrum_peaks(va_hi)
    t(f"vowel survives pitch doubling ({pa_hi})", any(abs(p - 730) < 150 for p in pa_hi))
    vw = voice(0, VOWELS["a"], whisper=True); pw = spectrum_peaks(vw)
    t(f"whisper /a/ peaks match voiced filter ({pw})", any(abs(p - 730) < 150 for p in pw) and any(abs(p - 1090) < 200 for p in pw))
    # PLANT: keytracked formants (formants scale with pitch) must flip the vowel reading
    vk = voice(240, tuple(F * 2 for F in VOWELS["a"])); pk = spectrum_peaks(vk)
    t("plant: keytracked formants flip /a/ reading", not any(abs(p - 730) < 150 for p in pk))
    pth, nfr = write("voice_a.wav", va)
    t("books: frames exact", nfr == int(SR * 0.6))
    print("check_voice:", "PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    check()
    write("voice_vowels.wav", sum((voice(120, VOWELS[v], 0.5) for v in "aeiou"), []))
    write("voice_morph_a_i.wav", morph(120, VOWELS["a"], VOWELS["i"]))
    write("voice_whisper_a.wav", voice(0, VOWELS["a"], whisper=True))
    write("lyrebird.wav", lyrebird())
    # phrase skeleton: "I am becoming" as formant trajectory ai-a-uh-ee-uh-i (vowel skeleton + pitch contour)
    seq = [("a", 130), ("i", 140), ("a", 120), ("e", 125), ("u", 115), ("i", 135)]
    write("voice_phrase.wav", sum((voice(f, VOWELS[v], 0.28) for v, f in seq), []))
    print("tracks written")

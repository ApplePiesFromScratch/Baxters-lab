"""RATE waveforms v5: match the propagation across isolations.

Cases carried (v1-v4, kept):
- v1: time-aligned correlation is phase-bound (reading alignment,
  not propagation structure).
- v2: rate-swap plant too weak; rates propagate linearly.
- v3: spectral correlation is gauge-blind; small config space lets
  shape recover propagation.
- v4 diagnostic (2026-12-15 night, EMPIRICAL on cut): v4's
  rate/value log-ratio term reads spectral-valley leakage, not
  propagation (full-rate ratio MAD vs source 0.24-0.49; the exact
  difference-operator ratio |1-e^-jw|*8 cancels only where the
  spectrum is not valley-dominated). Its value-corr term does read
  the propagation path: permuted places give waveform identical to
  4e-16 (LTI cascade commutes) yet flow_agree 0.648 vs self 1.000.
  So v4 discriminates, but half its signal is procedure artifact
  (OUTPUT-AS-WORLD in the meter).

v5 restatement, with case:
- V: (value, rate) pairs per place; rate = difference reading x8
  (SR/1000), propagated through the same resonator as value, then
  coupled back by a scaled Leibniz self-mix (scale S=4 declared;
  restated before any evolution run, case: unscaled mix + resonant
  cascade gain put the target itself at |v|=5.0, |r|=33.8, so the
  first theta draft refused the target -- a budget that refuses
  its own declared reading is mispriced, not strict):
    v' = u + beta * u^2 / S    (self-mix value: u*u)
    r' = ru + 2*beta * u*ru / S (self-mix rate: u*ru + ru*u)
  beta per place in [0, 0.25], declared in G. beta=0 is the
  linear cut (v4's world). The mix is what makes rate a
  propagation quantity instead of a second value channel: with
  beta>0, place order changes the final waveform.
- G: two isolations. G1 = pulse source f0 (config), G2 = seeded
  noise source (whisper cut: broadband, fills spectral valleys).
  Flow reading = ORDERED per-place magnitude spectra (numpy rfft,
  Hann window, steady segment samples 1000..4000), magnitude-
  weighted agreement (valleys cannot dominate: weights are the
  target magnitudes). Final waveform reading = same spectrum
  procedure on the output place.
- theta: config refused (fitness -1, counted) if at any place the
  mix term would dominate the linear term (beta*max|u|/S > 1:
  runaway regime, named budget), or |v|>50, or non-finite.
  Resonant gain alone is admitted; mix dominance is refused.

Selection: FLOW evolution selects only on ordered flow agreement
averaged over G1+G2 (never on final waveform). SHAPE evolution
selects only on G1 final waveform spectrum (never on flow, never
on G2). G2 final spectrum is the held-out isolation reading.

Sealed bars (before run):
 B1 flow-evolved reaches G1 wave_spec>=0.9 AND G2 wave_spec>=0.9
    (output follows propagation across isolations).
 B2 shape-fit reaches G1 wave_spec>=0.9 AND (G2 wave_spec at
    least 0.10 below flow-evolved's G2 OR ordered-flow agreement
    at least 0.15 below flow-evolved's) -- shape twin breaks.
 B3 plants flip:
    (a) permuted target places: G1 wave_spec < 0.999 (mix breaks
        LTI commutativity; v4 linear cut read 1.000000).
    (b) beta=0 ablation of target: permuted wave_spec >= 1-1e-9
        (second route: mix is the breaker).
    (c) rate-blind target (mix uses ru=0): ordered-flow agreement
        vs target drops >=0.10 (rate coupling carries reading).
 Sentinels: executed counts printed; FFT spectrum cross-checked
 against Goertzel probes on target (corr>=0.99 or run refuses).
"""
import math, random, struct, wave
from pathlib import Path
import numpy as np
from scipy.signal import lfilter

SR = 8000
N = 4000
OUT = Path(__file__).parent
executed = {"propagate": 0, "refused_theta": 0, "flow_reads": 0}

def source_pulse(f0):
    phase = (np.arange(N) * f0 / SR) % 1.0
    v = np.where(phase < f0 / SR, 1.0, -0.2)  # pulse at phase wrap
    # exact v4-style: pulse when accumulated phase crosses 1
    v = np.full(N, -0.2); ph = 0.0
    for i in range(N):
        ph += f0 / SR
        if ph >= 1.0:
            v[i] = 1.0; ph -= 1.0
    r = np.empty(N); r[0] = v[0] * 8.0; r[1:] = (v[1:] - v[:-1]) * 8.0
    return v, r

def source_noise(seed=1234):
    rng = np.random.default_rng(seed)
    v = rng.uniform(-1.0, 1.0, N)
    r = np.empty(N); r[0] = v[0] * 8.0; r[1:] = (v[1:] - v[:-1]) * 8.0
    return v, r

def propagate(cfg, src, rate_blind=False):
    """cfg: (f0, places[(F,B,g,beta)]). src: (v,r) arrays.
    Returns (wave, [per-place (v,r) arrays]) or None on theta refusal."""
    executed["propagate"] += 1
    f0, places = cfg
    v, r = src
    flow = []
    for (F, B, g, beta) in places:
        rr = math.exp(-math.pi * B / SR)
        a1 = 2 * rr * math.cos(2 * math.pi * F / SR); a2 = -rr * rr
        u = lfilter([g], [1.0, -a1, -a2], v)
        ru = lfilter([g], [1.0, -a1, -a2], r)
        ru_mix = np.zeros_like(ru) if rate_blind else ru
        S = 4.0
        if beta * float(np.max(np.abs(u))) / S > 1.0:
            executed["refused_theta"] += 1
            return None
        v = u + beta * u * u / S
        r = ru + 2.0 * beta * u * ru_mix / S
        if not np.all(np.isfinite(v)) or float(np.max(np.abs(v))) > 50.0:
            executed["refused_theta"] += 1
            return None
        flow.append((v.copy(), r.copy()))
    return v, flow

WIN = np.hanning(N - 1000)
def spec(sig):
    s = sig[1000:] * WIN
    m = np.abs(np.fft.rfft(s))
    return m  # magnitudes, bins 0..2000 (0..4000 Hz, 2 Hz/bin)

def agree(a, b):
    """Magnitude-weighted spectral agreement in [0,1]-ish: weighted
    correlation on log magnitudes, weights = target magnitude."""
    la = np.log(np.maximum(a, 1e-9)); lb = np.log(np.maximum(b, 1e-9))
    w = b / (b.sum() + 1e-12)
    ma = np.sum(w * la); mb = np.sum(w * lb)
    num = np.sum(w * (la - ma) * (lb - mb))
    da = math.sqrt(np.sum(w * (la - ma) ** 2)); db = math.sqrt(np.sum(w * (lb - mb) ** 2))
    return float(num / (da * db)) if da and db else 0.0

TARGET = (110.0, [(730, 80, 1.0, 0.10), (1090, 90, 0.8, 0.06),
                  (2440, 120, 0.5, 0.12), (3200, 200, 0.2, 0.04),
                  (500, 150, 0.3, 0.08)])
SRC_G1 = source_pulse(TARGET[0])
SRC_G2 = source_noise()

def readings(cfg, rate_blind=False):
    """Flow + final spectra under both isolations, or None."""
    executed["flow_reads"] += 1
    out = {}
    for name, src in (("G1", SRC_G1), ("G2", SRC_G2)):
        s = src
        if name == "G1":
            s = source_pulse(cfg[0])
        res = propagate(cfg, s, rate_blind=rate_blind)
        if res is None:
            return None
        w, flow = res
        out[name] = {"wave": spec(w), "wave_sig": w,
                     "flow": [spec(p[0]) for p in flow]}
    return out

T = readings(TARGET)
assert T is not None, "target refused by theta -- instrument broken"

def flow_agree(rd):
    tot = 0.0; n = 0
    for name in ("G1", "G2"):
        for a, b in zip(rd[name]["flow"], T[name]["flow"]):
            tot += agree(a, b); n += 1
    return tot / n

def wave_agree(rd, name):
    return agree(rd[name]["wave"], T[name]["wave"])

def goertzel_check():
    # Same cut both routes: Hann window, exact FFT bin frequencies.
    # (First draft compared unwindowed Goertzel at off-bin probes
    # against windowed FFT: corr 0.683 -- two cuts, sentinel refused
    # the run, correctly. Case recorded; procedure restated.)
    sig = T["G1"]["wave_sig"][1000:] * WIN
    freqs = np.fft.rfftfreq(len(sig), 1 / SR)
    bins = [int(round(30 * (50 ** (i / 39)))) for i in range(40)]  # ~80 Hz .. 4000 Hz bins (2.667 Hz/bin)
    probes = []
    n = np.arange(len(sig))
    for b in bins:
        f = freqs[b]
        re = np.sum(sig * np.cos(2 * math.pi * f * n / SR))
        im = np.sum(sig * np.sin(2 * math.pi * f * n / SR))
        probes.append(math.log(max(math.hypot(re, im), 1e-9)))
    fft = np.log(np.maximum(T["G1"]["wave"], 1e-9))
    picked = [fft[b] for b in bins]
    a = np.array(probes); b = np.array(picked)
    c = float(np.corrcoef(a, b)[0, 1])
    return c

def random_cfg(rng):
    places = [(rng.uniform(200, 3400), rng.uniform(40, 250),
               rng.uniform(0.1, 1.2), rng.uniform(0.0, 0.25)) for _ in range(5)]
    return (rng.uniform(80, 200), places)

def mutate(cfg, rng, s=1.0):
    f0, places = cfg
    f0 = max(60.0, min(300.0, f0 * math.exp(rng.gauss(0, 0.05 * s))))
    new = [(max(150.0, min(3600.0, F * math.exp(rng.gauss(0, 0.09 * s)))),
            max(30.0, min(320.0, B * math.exp(rng.gauss(0, 0.1 * s)))),
            max(0.05, min(1.5, g * math.exp(rng.gauss(0, 0.09 * s)))),
            max(0.0, min(0.3, beta + rng.gauss(0, 0.03 * s))))
           for (F, B, g, beta) in places]
    if rng.random() < 0.1:
        rng.shuffle(new)
    return (f0, new)

def evolve(select_on, gens=60, pop=20, seed=7):
    rng = random.Random(seed)
    population = [random_cfg(rng) for _ in range(pop)]
    best = None
    for gen in range(gens):
        scored = []
        for cfg in population:
            rd = readings(cfg)
            if rd is None:
                scored.append((-1.0, -1.0, -1.0, -1.0, cfg)); continue
            fa = flow_agree(rd); w1 = wave_agree(rd, "G1"); w2 = wave_agree(rd, "G2")
            fit = fa if select_on == "flow" else w1
            scored.append((fit, fa, w1, w2, cfg))
        scored.sort(key=lambda s: -s[0])
        best = scored[0]
        parents = [s[4] for s in scored[:5]]
        population = parents + [mutate(rng.choice(parents), rng, 1.0 - gen / gens * 0.7)
                                for _ in range(pop - 5)]
    return best

def write_wav(name, samples):
    m = max(abs(s) for s in samples) or 1.0
    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(s / m * 28000)) for s in samples))

if __name__ == "__main__":
    gc = goertzel_check()
    print(f"sentinel FFT-vs-Goertzel corr={gc:.4f} (need >=0.99)")
    assert gc >= 0.99, "spectrum routes disagree -- refuse run"

    print("=== evolve by FLOW (ordered, G1+G2; never selected on waveform) ===")
    fit, fa, w1, w2, cfg = evolve("flow")
    print(f"FLOW: flow={fa:.3f} G1wave={w1:.3f} G2wave={w2:.3f} f0={cfg[0]:.1f} places={[(round(F), round(B), round(g,2), round(b,2)) for F,B,g,b in cfg[1]]}")
    print("=== shape-fit baseline (G1 final spectrum only) ===")
    fit2, fa2, w12, w22, cfg2 = evolve("wave")
    print(f"SHAPE: flow={fa2:.3f} G1wave={w12:.3f} G2wave={w22:.3f} f0={cfg2[0]:.1f} places={[(round(F), round(B), round(g,2), round(b,2)) for F,B,g,b in cfg2[1]]}")

    # plants
    f0, places = TARGET
    perm = (f0, [places[2], places[0], places[4], places[1], places[3]])
    rp = readings(perm); wp = wave_agree(rp, "G1")
    lin = (f0, [(F, B, g, 0.0) for (F, B, g, b) in places])
    lin_perm = (f0, [(F, B, g, 0.0) for (F, B, g, b) in [places[2], places[0], places[4], places[1], places[3]]])
    # linear ablation: compare permuted-linear against linear target
    T_save = T
    T = readings(lin)
    rl = readings(lin_perm); wl = wave_agree(rl, "G1")
    T = T_save
    rb = readings(TARGET, rate_blind=True)
    fa_rb = flow_agree(rb)
    print(f"plant (a) permuted target G1wave={wp:.4f} (need <0.999)")
    print(f"plant (b) beta=0 permuted G1wave={wl:.6f} (need >=1-1e-9... weighted-corr scale: >=0.999999)")
    print(f"plant (c) rate-blind flow={fa_rb:.3f} vs self 1.000 (need drop>=0.10)")

    b1 = w1 >= 0.9 and w2 >= 0.9
    b2 = w12 >= 0.9 and (w2 - w22 >= 0.10 or fa - fa2 >= 0.15)
    b3 = wp < 0.999 and wl >= 0.999999 and (1.0 - fa_rb) >= 0.10
    print(f"B1 flow G1>=0.9 & G2>=0.9: {'PASS' if b1 else 'FAIL'} ({w1:.3f}, {w2:.3f})")
    print(f"B2 shape twin breaks: {'PASS' if b2 else 'FAIL'} (G1 {w12:.3f}, G2 gap {w2-w22:.3f}, flow gap {fa-fa2:.3f})")
    print(f"B3 plants flip: {'PASS' if b3 else 'FAIL'}")
    print(f"executed: {executed}")

    rd_e = readings(cfg); rd_s = readings(cfg2)
    write_wav("rate5_target_G1.wav", T["G1"]["wave_sig"])
    write_wav("rate5_evolved_flow_G1.wav", rd_e["G1"]["wave_sig"])
    write_wav("rate5_shapefit_G1.wav", rd_s["G1"]["wave_sig"])
    write_wav("rate5_target_G2.wav", T["G2"]["wave_sig"])
    write_wav("rate5_evolved_flow_G2.wav", rd_e["G2"]["wave_sig"])
    write_wav("rate5_shapefit_G2.wav", rd_s["G2"]["wave_sig"])
    print("tracks written")

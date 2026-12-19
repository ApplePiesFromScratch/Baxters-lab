"""RATE waveforms v4: degeneracy + gauge-sensitive flow metric.

v3 case (kept): spectral correlation is gauge-blind (invariant to
per-place rate rescaling; gauge plant read 1.000), and in a small
config space shape nearly determines propagation. v4 makes the
distinction testable:
- Degenerate config space: 5 places, permutable order, two source
  types (pulse / pulse+noise). Many propagations can share a
  waveform spectrum.
- Gauge-sensitive flow metric: per place, the rate/value ratio
  spectrum (log |rate spectrum| - log |value spectrum|) compared by
  MEAN ABSOLUTE DIFFERENCE under the declared gauge — rescaling
  rates moves it. Plus value-spectrum shape agreement.
Sealed bars:
 B1 flow-evolved (gauge-sensitive metric, never selected on
    waveform) reaches wave_spec >= 0.9.
 B2 shape-fit reaches wave_spec >= 0.9 with gauge-flow agreement
    at least 0.15 BELOW flow-evolved (degenerate shape twin:
    same form, different propagation).
 B3 gauge plant: rescaling target rates moves gauge-flow
    agreement by >= 0.2 (metric is gauge-sensitive).
"""
import math, random, struct, wave
from pathlib import Path

SR = 8000; N = 2000
OUT = Path(__file__).parent

def propagate(cfg):
    f0, src_type, places = cfg
    src = []; phase = 0.0; x = 0xACE1
    for i in range(N):
        phase += f0 / SR
        v = 1.0 if phase >= 1.0 else -0.2
        if phase >= 1.0: phase -= 1.0
        if src_type == 1:
            x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF
            v = 0.7 * v + 0.3 * (x / 32768.0 - 1.0)
        r = (v - (src[-1][0] if src else 0.0)) * SR / 1000.0
        src.append((v, r))
    flow = []; sig = src
    for (F, B, g) in places:
        rr = math.exp(-math.pi * B / SR)
        a1 = 2 * rr * math.cos(2 * math.pi * F / SR); a2 = -rr * rr
        out = []; y1 = (0.0, 0.0); y2 = (0.0, 0.0)
        for xx in sig:
            y = (g * xx[0] + a1 * y1[0] + a2 * y2[0], g * xx[1] + a1 * y1[1] + a2 * y2[1])
            out.append(y); y2 = y1; y1 = y
        sig = out
        flow.append([sig[i] for i in range(0, N, 10)])
    return [s[0] for s in sig], flow

def corr(a, b):
    n = len(a); ma = sum(a)/n; mb = sum(b)/n
    num = sum((x-ma)*(y-mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x-ma)**2 for x in a)); db = math.sqrt(sum((y-mb)**2 for y in b))
    return num / (da*db) if da and db else 0.0

def spectrum(sig, bins=80):
    out = []
    for i in range(bins):
        f = 80 * (47.5 ** (i / (bins - 1)))
        re = sum(sig[j] * math.cos(2 * math.pi * f * j / SR) for j in range(0, len(sig), 2))
        im = sum(sig[j] * math.sin(2 * math.pi * f * j / SR) for j in range(0, len(sig), 2))
        out.append(math.log(max(math.hypot(re, im), 1e-9)))
    return out

TARGET = (110.0, 0, [(730, 80, 1.0), (1090, 90, 0.8), (2440, 120, 0.5), (3200, 200, 0.2), (500, 150, 0.3)])
t_wave, t_flow = propagate(TARGET)
T_WAVE_SPEC = spectrum(t_wave)

def gauge_flow(flow):
    """Per-place (value spectrum, rate/value ratio spectrum)."""
    out = []
    for place in flow:
        vs = spectrum([x[0] for x in place] * 10)
        rs = spectrum([x[1] for x in place] * 10)
        out.append((vs, [r - v for r, v in zip(rs, vs)]))
    return out

T_GF = gauge_flow(t_flow)

def flow_agree(flow):
    gf = gauge_flow(flow)
    # match places by best value-spectrum pairing (order-free propagation reading)
    used = set(); total = 0.0
    for vs, ratio in gf:
        best, bi = -2, -1
        for i, (tvs, tr) in enumerate(T_GF):
            if i in used: continue
            c = corr(vs, tvs)
            if c > best: best, bi = c, i
        used.add(bi)
        tvs, tr = T_GF[bi]
        mad = sum(abs(a - b) for a, b in zip(ratio, tr)) / len(ratio)
        total += 0.5 * best + 0.5 * math.exp(-mad)
    return total / len(gf)

def wave_spec_agree(w):
    return corr(spectrum(w), T_WAVE_SPEC)

def random_cfg(rng):
    places = [(rng.uniform(200, 3400), rng.uniform(40, 250), rng.uniform(0.1, 1.2)) for _ in range(5)]
    return (rng.uniform(80, 200), rng.randint(0, 1), places)

def mutate(cfg, rng, s=1.0):
    f0, st, places = cfg
    f0 = max(60.0, min(300.0, f0 * math.exp(rng.gauss(0, 0.05 * s))))
    if rng.random() < 0.05: st = 1 - st
    new = [(max(150.0, min(3600.0, F * math.exp(rng.gauss(0, 0.09 * s)))),
            max(30.0, min(320.0, B * math.exp(rng.gauss(0, 0.1 * s)))),
            max(0.05, min(1.5, g * math.exp(rng.gauss(0, 0.09 * s))))) for (F, B, g) in places]
    if rng.random() < 0.1: rng.shuffle(new)
    return (f0, st, new)

def evolve(select_on, gens=90, pop=24, seed=7):
    rng = random.Random(seed)
    population = [random_cfg(rng) for _ in range(pop)]
    best = None
    for gen in range(gens):
        scored = []
        for cfg in population:
            w, f = propagate(cfg)
            fa = flow_agree(f); wa = wave_spec_agree(w)
            fit = fa if select_on == "flow" else wa
            scored.append((fit, fa, wa, corr(w, t_wave), cfg))
        scored.sort(key=lambda s: -s[0])
        best = scored[0]
        parents = [s[4] for s in scored[:6]]
        population = parents + [mutate(rng.choice(parents), rng, 1.0 - gen / gens * 0.8) for _ in range(pop - 6)]
    return best

def write_wav(name, samples):
    m = max(abs(s) for s in samples) or 1.0
    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(s / m * 28000)) for s in samples))

if __name__ == "__main__":
    fit, fa, wa, wc, cfg = evolve("flow")
    print(f"FLOW: gauge_flow={fa:.3f} wave_spec={wa:.3f} wave_corr={wc:.3f} f0={cfg[0]:.1f} src={cfg[1]} places={[(round(F), round(B), round(g, 2)) for F, B, g in cfg[2]]}")
    fit2, fa2, wa2, wc2, cfg2 = evolve("wave")
    print(f"SHAPE: gauge_flow={fa2:.3f} wave_spec={wa2:.3f} wave_corr={wc2:.3f} f0={cfg2[0]:.1f} src={cfg2[1]} places={[(round(F), round(B), round(g, 2)) for F, B, g in cfg2[2]]}")
    gauged = [[(x[0], x[1] * (0.25 + 0.6 * i)) for x in place] for i, place in enumerate(t_flow)]
    fa_g = flow_agree(gauged)
    print(f"plant gauge-change: gauge_flow={fa_g:.3f} (target self-agreement 1.000)")
    print(f"B1 flow wave_spec>=0.9: {'PASS' if wa >= 0.9 else 'FAIL'} ({wa:.3f})")
    print(f"B2 shape twin: wave>=0.9 & flow 0.15 below: {'PASS' if wa2 >= 0.9 and fa - fa2 >= 0.15 else 'FAIL'} (wave {wa2:.3f}, flow gap {fa - fa2:.3f})")
    print(f"B3 gauge plant moves >=0.2: {'PASS' if 1.0 - fa_g >= 0.2 else 'FAIL'} ({fa_g:.3f})")
    w_evo, _ = propagate(cfg); w_fit, _ = propagate(cfg2)
    write_wav("rate4_evolved_flow.wav", w_evo); write_wav("rate4_shapefit.wav", w_fit); write_wav("rate4_target.wav", t_wave)
    print("tracks written")

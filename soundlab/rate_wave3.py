"""RATE waveforms v3: stronger evolution, gauge plant.

v2 findings (kept): flow selection found f0=110.0 exact + F1 755 vs
730 target; flow_spec 0.891 vs shape-fit 0.748; wave_corr 0.426 vs
-0.012. Bars failed on strength, not direction. v2 plant was weak:
rate spectrum is structurally ~f x value spectrum (rates propagate
linearly here), so swapping rates between places barely moves
spectral agreement (0.957). The RATE distinction that matters is
rate-under-isolation: rate(P,G) changes with G while values do not.

v3 changes (bars unchanged from v2; effort and plant strengthened):
- spectrum: 120 probes, log-magnitude, no log1p compression.
- evolution: 120 gens x 28 pop, 2 restarts, elitism.
- plant: gauge change — target rates read under G' (place-dependent
  rescale) must drop flow agreement; waveform untouched.
Bars: B1 wave_spec>=0.9 & wave_corr>=0.5; B2 shape-fit wave_spec>=0.9
with flow < flow-evolved; B3 gauge plant flow < 0.7.
"""
import math, random, struct, wave
from rate_wave import propagate, t_wave, t_flow, corr, mutate, random_cfg, SR, OUT

def spectrum(sig, bins=120):
    out = []
    for i in range(bins):
        f = 80 * (47.5 ** (i / (bins - 1)))
        re = sum(sig[j] * math.cos(2 * math.pi * f * j / SR) for j in range(0, len(sig), 2))
        im = sum(sig[j] * math.sin(2 * math.pi * f * j / SR) for j in range(0, len(sig), 2))
        out.append(math.log(max(math.hypot(re, im), 1e-9)))
    return out

def flow_spec(flow):
    specs = []
    for place in flow:
        specs.append(spectrum([x[0] for x in place] * 10))
        specs.append(spectrum([x[1] for x in place] * 10))
    return specs

T_FLOW_SPEC = flow_spec(t_flow); T_WAVE_SPEC = spectrum(t_wave)

def flow_agree(flow):
    fs = flow_spec(flow)
    return sum(corr(a, b) for a, b in zip(fs, T_FLOW_SPEC)) / len(fs)

def wave_spec_agree(w):
    return corr(spectrum(w), T_WAVE_SPEC)

def evolve(select_on, gens=120, pop=28, seed=7):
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
    bests = [evolve("flow", seed=s) for s in (7, 21)]
    fit, fa, wa, wc, cfg = max(bests, key=lambda b: b[1])
    print(f"FLOW: flow_spec={fa:.3f} wave_spec={wa:.3f} wave_corr={wc:.3f} f0={cfg[0]:.1f} places={[(round(F), round(B), round(g, 2)) for F, B, g in cfg[1]]}")
    fit2, fa2, wa2, wc2, cfg2 = evolve("wave")
    print(f"SHAPE: flow_spec={fa2:.3f} wave_spec={wa2:.3f} wave_corr={wc2:.3f} f0={cfg2[0]:.1f} places={[(round(F), round(B), round(g, 2)) for F, B, g in cfg2[1]]}")
    gauged = [[(x[0], x[1] * (0.3 + 0.5 * i)) for x in place] for i, place in enumerate(t_flow)]
    fa_g = flow_agree(gauged)
    print(f"plant gauge-change: flow_spec={fa_g:.3f}")
    print(f"B1: {'PASS' if wa >= 0.9 and wc >= 0.5 else 'FAIL'} ({wa:.3f}, {wc:.3f})")
    print(f"B2: {'PASS' if wa2 >= 0.9 and fa2 < fa else 'FAIL'} (wave_spec {wa2:.3f}, flow {fa2:.3f} vs {fa:.3f})")
    print(f"B3: {'PASS' if fa_g < 0.7 else 'FAIL'} ({fa_g:.3f})")
    w_evo, _ = propagate(cfg); w_fit, _ = propagate(cfg2)
    write_wav("rate3_evolved_flow.wav", w_evo); write_wav("rate3_shapefit.wav", w_fit)
    print("tracks written")

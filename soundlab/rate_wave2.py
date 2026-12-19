"""RATE waveforms v2: match the propagation, phase-free.

Case for restatement (v1): time-aligned correlation is phase-bound;
pulse phase alignment is a reading alignment, not propagation
structure, so v1's flow metric punished correct propagations with
wrong phase (flow-evolved wave_corr 0.001; shape-fit found f0=109.9
and near formants yet corr 0.55). Propagation identity lives in the
transfer pattern: per-place magnitude spectra of value AND rate
fields. v2 selects on spectral flow agreement only.

Sealed bars (before run):
 B1 flow-evolved (never selected on waveform) reaches waveform
    spectral agreement >= 0.9 AND time-domain wave corr >= 0.5
    (phase may differ; spectrum must follow).
 B2 shape-fit baseline reaches waveform spectral >= 0.9 with flow
    spectral < flow-evolved's (shape cheaper than propagation).
 B3 plant: rates swapped between places (wrong propagation, values
    kept) drops flow spectral below 0.6 while waveform spectral
    stays 1.0 by construction.
"""
import math, random, struct, wave
from pathlib import Path
from rate_wave import propagate, TARGET, t_wave, t_flow, corr, mutate, random_cfg, SR, N, OUT

def spectrum(sig, bins=60):
    # magnitude spectrum on log-spaced probes 100..3800 Hz
    out = []
    for i in range(bins):
        f = 100 * (38 ** (i / (bins - 1)))
        re = sum(sig[j] * math.cos(2 * math.pi * f * j / SR) for j in range(0, len(sig), 2))
        im = sum(sig[j] * math.sin(2 * math.pi * f * j / SR) for j in range(0, len(sig), 2))
        out.append(math.log1p(math.hypot(re, im)))
    return out

def flow_spec(flow):
    specs = []
    for place in flow:
        specs.append(spectrum([x[0] for x in place] * 10))
        specs.append(spectrum([x[1] for x in place] * 10))
    return specs

T_FLOW_SPEC = flow_spec(t_flow)
T_WAVE_SPEC = spectrum(t_wave)

def flow_agree(flow):
    fs = flow_spec(flow)
    return sum(corr(a, b) for a, b in zip(fs, T_FLOW_SPEC)) / len(fs)

def wave_spec_agree(w):
    return corr(spectrum(w), T_WAVE_SPEC)

def evolve(select_on, gens=50, pop=20, seed=7):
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
        parents = [s[4] for s in scored[:5]]
        population = parents + [mutate(rng.choice(parents), rng, 1.0 - gen / gens * 0.7) for _ in range(pop - 5)]
    return best

def write_wav(name, samples):
    m = max(abs(s) for s in samples) or 1.0
    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(s / m * 28000)) for s in samples))

if __name__ == "__main__":
    print("=== evolve by FLOW spectrum (never selected on waveform) ===")
    fit, fa, wa, wc, cfg = evolve("flow")
    print(f"flow_spec={fa:.3f} wave_spec={wa:.3f} wave_corr={wc:.3f} f0={cfg[0]:.1f} places={[(round(F), round(B), round(g, 2)) for F, B, g in cfg[1]]}")
    print("=== shape-fit baseline (waveform spectrum only) ===")
    fit2, fa2, wa2, wc2, cfg2 = evolve("wave")
    print(f"flow_spec={fa2:.3f} wave_spec={wa2:.3f} wave_corr={wc2:.3f} f0={cfg2[0]:.1f} places={[(round(F), round(B), round(g, 2)) for F, B, g in cfg2[1]]}")
    # plant: swap rates between places 0 and 2
    swapped = []
    for i, place in enumerate(t_flow):
        src = t_flow[2 - i] if i != 1 else place
        swapped.append([(place[j][0], src[j][1]) for j in range(len(place))])
    fa_sw = flow_agree(swapped)
    print(f"plant rate-swap: flow_spec={fa_sw:.3f} (waveform spectral stays 1.000)")
    b1 = wa >= 0.9 and wc >= 0.5
    b2 = wa2 >= 0.9 and fa2 < fa
    b3 = fa_sw < 0.6
    print(f"B1 flow-evolved: wave_spec>=0.9 & wave_corr>=0.5: {'PASS' if b1 else 'FAIL'} ({wa:.3f}, {wc:.3f})")
    print(f"B2 shape-fit cheaper propagation: {'PASS' if b2 else 'FAIL'} (wave_spec {wa2:.3f}, flow {fa2:.3f} vs {fa:.3f})")
    print(f"B3 plant flow<0.6: {'PASS' if b3 else 'FAIL'} ({fa_sw:.3f})")
    w_evo, _ = propagate(cfg); w_fit, _ = propagate(cfg2)
    write_wav("rate2_evolved_flow.wav", w_evo); write_wav("rate2_shapefit.wav", w_fit)
    print("tracks written")

"""RATE waveforms: match the propagation, not the form. Evolve, don't fit.

Frame (James 2026-12-15): RATE readings are (value, rate) pairs that
propagate without collapsing to scalars. A waveform here is not a shape
to fit; it is the value-projection of a propagation. The experiment:
evolve propagation configurations selected ONLY on flow agreement
(value+rate fields at internal places), never on the output waveform,
and see whether output agreement follows. Contrast: a shape-fit
baseline selected on waveform agreement alone.

Sealed bars (before run):
 B1 evolved-by-flow config reaches waveform corr >= 0.9 without ever
    being selected on waveform.
 B2 shape-fit baseline reaches waveform corr >= 0.9 while flow corr
    stays < 0.5 (shape without propagation = collapse).
 B3 plant: rate-shuffled propagation (values kept, rates permuted)
    keeps waveform corr high but flow corr drops below 0.3.
Books: latches counted; mix is Leibniz (a,b)(c,d)=(ac, ad+bc).
"""
import math, random, struct, wave
from pathlib import Path

SR = 8000
N = 2000  # 0.25 s
OUT = Path(__file__).parent

def mix(p, q):
    return (p[0]*q[0], p[0]*q[1] + p[1]*q[0])

def add(p, q):
    return (p[0]+q[0], p[1]+q[1])

def scale(p, s):
    return (p[0]*s, p[1]*s)

def propagate(cfg):
    """cfg: (f0, [(F,B,gain)...]) -> (waveform values, flow field)
    Flow field: (value,rate) at each place output, sampled every 10 latches.
    Rates propagate by the mix rule; nothing collapses until the tap."""
    f0, places = cfg
    # source: pulse train as (value, rate); rate = local slope reading
    src = []
    phase = 0.0
    for i in range(N):
        phase += f0 / SR
        v = 1.0 if phase >= 1.0 else -0.2
        if phase >= 1.0: phase -= 1.0
        r = (v - (src[-1][0] if src else 0.0)) * SR / 1000.0
        src.append((v, r))
    flow = []
    sig = src
    for (F, B, g) in places:
        rr = math.exp(-math.pi * B / SR)
        a1 = 2 * rr * math.cos(2 * math.pi * F / SR); a2 = -rr * rr
        out = []; y1 = (0.0, 0.0); y2 = (0.0, 0.0)
        for x in sig:
            y = add(scale(x, g), add(scale(y1, a1), scale(y2, a2)))
            out.append(y); y2 = y1; y1 = y
        sig = out
        flow.append([sig[i] for i in range(0, N, 10)])
    return [s[0] for s in sig], flow

def corr(a, b):
    n = len(a); ma = sum(a)/n; mb = sum(b)/n
    num = sum((x-ma)*(y-mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x-ma)**2 for x in a)); db = math.sqrt(sum((y-mb)**2 for y in b))
    return num / (da*db) if da and db else 0.0

def flow_corr(f1, f2):
    cs = []
    for p1, p2 in zip(f1, f2):
        cs.append(corr([x[0] for x in p1], [x[0] for x in p2]))
        cs.append(corr([x[1] for x in p1], [x[1] for x in p2]))
    return sum(cs)/len(cs)

TARGET = (110.0, [(730, 80, 1.0), (1090, 90, 0.8), (2440, 120, 0.5)])
t_wave, t_flow = propagate(TARGET)

def mutate(cfg, rng, strength=1.0):
    f0, places = cfg
    f0 = max(60.0, min(300.0, f0 * math.exp(rng.gauss(0, 0.05*strength))))
    new = []
    for (F, B, g) in places:
        F = max(150.0, min(3500.0, F * math.exp(rng.gauss(0, 0.08*strength))))
        B = max(30.0, min(300.0, B * math.exp(rng.gauss(0, 0.1*strength))))
        g = max(0.1, min(1.5, g * math.exp(rng.gauss(0, 0.08*strength))))
        new.append((F, B, g))
    return (f0, new)

def random_cfg(rng):
    return (rng.uniform(80, 200), [(rng.uniform(200, 3000), rng.uniform(40, 200), rng.uniform(0.3, 1.2)) for _ in range(3)])

def evolve(select_on, gens=60, pop=24, seed=7):
    rng = random.Random(seed)
    population = [random_cfg(rng) for _ in range(pop)]
    best = None
    for gen in range(gens):
        scored = []
        for cfg in population:
            w, f = propagate(cfg)
            fc = flow_corr(f, t_flow); wc = corr(w, t_wave)
            fit = fc if select_on == "flow" else wc
            scored.append((fit, fc, wc, cfg))
        scored.sort(key=lambda s: -s[0])
        best = scored[0]
        parents = [s[3] for s in scored[:6]]
        population = parents + [mutate(rng.choice(parents), rng, 1.0 - gen/gens*0.7) for _ in range(pop - 6)]
    return best  # (fit, flow_corr, wave_corr, cfg)

def write_wav(name, samples):
    m = max(abs(s) for s in samples) or 1.0
    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(s/m*28000)) for s in samples))

if __name__ == "__main__":
    print("=== evolve by FLOW (never selected on waveform) ===")
    fit, fc, wc, cfg = evolve("flow")
    print(f"flow_corr={fc:.3f} wave_corr={wc:.3f} cfg f0={cfg[0]:.1f} places={[(round(F),round(B),round(g,2)) for F,B,g in cfg[1]]}")
    print("=== shape-fit baseline (selected on waveform only) ===")
    fit2, fc2, wc2, cfg2 = evolve("wave")
    print(f"flow_corr={fc2:.3f} wave_corr={wc2:.3f} cfg f0={cfg2[0]:.1f} places={[(round(F),round(B),round(g,2)) for F,B,g in cfg2[1]]}")
    # plant: shuffle rates in target flow
    rng = random.Random(1)
    shuf = []
    for place in t_flow:
        rates = [x[1] for x in place]; rng.shuffle(rates)
        shuf.append([(place[i][0], rates[i]) for i in range(len(place))])
    fc_shuf = flow_corr(shuf, t_flow)
    print(f"plant rate-shuffle: flow_corr={fc_shuf:.3f} (waveform untouched, corr=1.000)")
    b1 = wc >= 0.9; b2 = wc2 >= 0.9 and fc2 < 0.5; b3 = fc_shuf < 0.3
    print(f"B1 flow-evolved wave>=0.9: {'PASS' if b1 else 'FAIL'} ({wc:.3f})")
    print(f"B2 shape-fit wave>=0.9 & flow<0.5: {'PASS' if b2 else 'FAIL'} (wave {wc2:.3f}, flow {fc2:.3f})")
    print(f"B3 plant flow<0.3: {'PASS' if b3 else 'FAIL'} ({fc_shuf:.3f})")
    w_evo, _ = propagate(cfg); w_fit, _ = propagate(cfg2)
    write_wav("rate_target.wav", t_wave); write_wav("rate_evolved_flow.wav", w_evo); write_wav("rate_shapefit.wav", w_fit)
    print("tracks written: rate_target / rate_evolved_flow / rate_shapefit")

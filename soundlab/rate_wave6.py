"""RATE waveforms v6: rate must drive value, or it is a second channel.

v5 case (kept, EMPIRICAL): plant (c) read flow=1.000 under
rate-blind -- because v5's value path never read the rate channel
(v' = u + beta*u^2/S uses u only; flow readings used value spectra
only). The plant caught the design flaw mechanically: a (value,
rate) pair whose rate never enters the value propagation is two
value channels wearing RATE notation. In PL terms, rate enters a
value reading only through G: reading P under isolation G. v6
declares that map per place:

  drive x = v + gamma * r/8     (rate read into value under the
                                 place's declared gauge gamma;
                                 r/8 undoes the SR/1000 rate scale)
  u  = resonator(x);  ru = resonator(r)
  v' = u + beta * u^2 / S       (Leibniz self-mix, value part)
  r' = ru + 2*beta * u*ru / S   (Leibniz self-mix, rate part)

Place outputs are divided by the resonator's white-noise RMS gain
sqrt(sum h^2), computed from declared (F,B,g) alone (restated
before any evolution run, case: unnormalized, G2 noise drives
place 0 to |u|=13.75 and the mix cascade explodes to 1e9 by
place 4, while G1 stays tame -- the refusal was reading the
isolation's input power, not mix dominance. Normalization is
part of G, declared, same formula both isolations).
gamma per place in [0, 0.6], beta in [0, 0.3], S=2. Target betas
raised (v5's mix was a 2-15% perturbation; near-LTI systems let
the transfer product determine every isolation's spectrum, so
shape twins could not break -- v5 SHAPE G2=0.851 beat FLOW's
0.815). Flow reading now includes per-place RATE spectra as well
as value spectra (ordered, both isolations, magnitude-weighted):
with gamma drive, rate spectra carry propagation the value
spectra alone do not.

theta: refuse if beta*max|u|/S > 1 at any place (mix dominance),
|v|>50, or non-finite. Counted.

Selection unchanged: FLOW on ordered flow (G1+G2, value+rate
spectra), never final waveform; SHAPE on G1 final spectrum only.
Search strengthened (v5 FLOW stalled at an f0-octave local
optimum, flow 0.701): pop 36, gens 160, 3 seeds keep best,
occasional f0 octave mutation (declared search move).

Sealed bars (before run; B1/B2 thresholds carried from v5):
 B1 flow-evolved: G1 wave>=0.9 AND G2 wave>=0.9.
 B2 shape-fit: G1 wave>=0.9 AND (G2 gap>=0.10 OR flow gap>=0.15).
 B3 plants flip:
    (a) permuted target: G1 wave < 0.999.
    (b) linear ablation (beta=0, gamma=0): permuted G1 wave
        >= 0.999999 (mix+gauge drive are the breakers).
    (c) rate-blind target (gamma drive zeroed, mix kept):
        flow agreement drops >=0.10 vs self.
    (d) mix-blind target (beta=0, gamma kept): flow agreement
        drops >=0.05 vs self (mix carries reading beyond drive).
 Sentinel: FFT-vs-Goertzel corr>=0.99 or refuse; executed counts.
"""
import math, random, struct, wave
from pathlib import Path
import numpy as np
from scipy.signal import lfilter

SR = 8000
N = 4000
S_MIX = 2.0
OUT = Path(__file__).parent
executed = {"propagate": 0, "refused_theta": 0, "flow_reads": 0}

def source_pulse(f0):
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

def propagate(cfg, src, rate_blind=False, mix_blind=False):
    executed["propagate"] += 1
    f0, places = cfg
    v, r = src
    flow = []
    for (F, B, g, beta, gamma) in places:
        rr = math.exp(-math.pi * B / SR)
        a1 = 2 * rr * math.cos(2 * math.pi * F / SR); a2 = -rr * rr
        x = v if rate_blind else v + gamma * r / 8.0
        h = lfilter([g], [1.0, -a1, -a2], np.concatenate([[1.0], np.zeros(1999)]))
        ngain = float(np.sqrt(np.sum(h * h))) or 1.0
        u = lfilter([g], [1.0, -a1, -a2], x) / ngain
        ru = lfilter([g], [1.0, -a1, -a2], r) / ngain
        b = 0.0 if mix_blind else beta
        if b * float(np.max(np.abs(u))) / S_MIX > 1.0:
            executed["refused_theta"] += 1
            return None
        v = u + b * u * u / S_MIX
        r = ru + 2.0 * b * u * ru / S_MIX
        if not np.all(np.isfinite(v)) or float(np.max(np.abs(v))) > 50.0:
            executed["refused_theta"] += 1
            return None
        flow.append((v.copy(), r.copy()))
    return v, flow

WIN = np.hanning(N - 1000)
def spec(sig):
    return np.abs(np.fft.rfft(sig[1000:] * WIN))

def agree(a, b):
    la = np.log(np.maximum(a, 1e-9)); lb = np.log(np.maximum(b, 1e-9))
    w = b / (b.sum() + 1e-12)
    ma = np.sum(w * la); mb = np.sum(w * lb)
    num = np.sum(w * (la - ma) * (lb - mb))
    da = math.sqrt(np.sum(w * (la - ma) ** 2)); db = math.sqrt(np.sum(w * (lb - mb) ** 2))
    return float(num / (da * db)) if da and db else 0.0

TARGET = (110.0, [(730, 80, 1.0, 0.20, 0.30), (1090, 90, 0.8, 0.15, 0.20),
                  (2440, 120, 0.5, 0.25, 0.40), (3200, 200, 0.2, 0.10, 0.15),
                  (500, 150, 0.3, 0.18, 0.25)])
SRC_G2 = source_noise()

def readings(cfg, rate_blind=False, mix_blind=False):
    executed["flow_reads"] += 1
    out = {}
    for name, src in (("G1", source_pulse(cfg[0])), ("G2", SRC_G2)):
        res = propagate(cfg, src, rate_blind=rate_blind, mix_blind=mix_blind)
        if res is None:
            return None
        w, flow = res
        out[name] = {"wave": spec(w), "wave_sig": w,
                     "flow": [(spec(p[0]), spec(p[1])) for p in flow]}
    return out

T = readings(TARGET)
assert T is not None, "target refused by theta -- instrument broken"

def flow_agree(rd):
    tot = 0.0; n = 0
    for name in ("G1", "G2"):
        for (av, ar), (bv, br) in zip(rd[name]["flow"], T[name]["flow"]):
            tot += 0.5 * agree(av, bv) + 0.5 * agree(ar, br); n += 1
    return tot / n

def wave_agree(rd, name):
    return agree(rd[name]["wave"], T[name]["wave"])

def goertzel_check():
    sig = T["G1"]["wave_sig"][1000:] * WIN
    freqs = np.fft.rfftfreq(len(sig), 1 / SR)
    bins = [int(round(30 * (50 ** (i / 39)))) for i in range(40)]
    n = np.arange(len(sig)); probes = []
    for b in bins:
        f = freqs[b]
        re = np.sum(sig * np.cos(2 * math.pi * f * n / SR))
        im = np.sum(sig * np.sin(2 * math.pi * f * n / SR))
        probes.append(math.log(max(math.hypot(re, im), 1e-9)))
    fft = np.log(np.maximum(T["G1"]["wave"], 1e-9))
    return float(np.corrcoef(np.array(probes), np.array([fft[b] for b in bins]))[0, 1])

def random_cfg(rng):
    places = [(rng.uniform(200, 3400), rng.uniform(40, 250), rng.uniform(0.1, 1.2),
               rng.uniform(0.0, 0.3), rng.uniform(0.0, 0.6)) for _ in range(5)]
    return (rng.uniform(80, 200), places)

def mutate(cfg, rng, s=1.0):
    f0, places = cfg
    f0 = max(60.0, min(300.0, f0 * math.exp(rng.gauss(0, 0.05 * s))))
    if rng.random() < 0.03:
        f0 = max(60.0, min(300.0, f0 * rng.choice([0.5, 2.0])))
    new = [(max(150.0, min(3600.0, F * math.exp(rng.gauss(0, 0.09 * s)))),
            max(30.0, min(320.0, B * math.exp(rng.gauss(0, 0.1 * s)))),
            max(0.05, min(1.5, g * math.exp(rng.gauss(0, 0.09 * s)))),
            max(0.0, min(0.35, beta + rng.gauss(0, 0.04 * s))),
            max(0.0, min(0.7, gamma + rng.gauss(0, 0.06 * s))))
           for (F, B, g, beta, gamma) in places]
    if rng.random() < 0.1:
        rng.shuffle(new)
    return (f0, new)

def evolve(select_on, gens=160, pop=36, seed=7):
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
        parents = [s[4] for s in scored[:8]]
        population = parents + [mutate(rng.choice(parents), rng, 1.0 - gen / gens * 0.7)
                                for _ in range(pop - 8)]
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

    best_flow = None
    for seed in (7, 21, 42):
        r = evolve("flow", seed=seed)
        print(f"flow seed {seed}: flow={r[1]:.3f} G1={r[2]:.3f} G2={r[3]:.3f} f0={r[4][0]:.1f}")
        if best_flow is None or r[0] > best_flow[0]:
            best_flow = r
    fit, fa, w1, w2, cfg = best_flow
    print(f"FLOW best: flow={fa:.3f} G1wave={w1:.3f} G2wave={w2:.3f} f0={cfg[0]:.1f} places={[(round(F), round(B), round(g,2), round(b,2), round(gm,2)) for F,B,g,b,gm in cfg[1]]}")

    best_shape = None
    for seed in (7, 21, 42):
        r = evolve("wave", seed=seed)
        print(f"shape seed {seed}: flow={r[1]:.3f} G1={r[2]:.3f} G2={r[3]:.3f} f0={r[4][0]:.1f}")
        if best_shape is None or r[0] > best_shape[0]:
            best_shape = r
    fit2, fa2, w12, w22, cfg2 = best_shape
    print(f"SHAPE best: flow={fa2:.3f} G1wave={w12:.3f} G2wave={w22:.3f} f0={cfg2[0]:.1f} places={[(round(F), round(B), round(g,2), round(b,2), round(gm,2)) for F,B,g,b,gm in cfg2[1]]}")

    f0, places = TARGET
    perm = (f0, [places[2], places[0], places[4], places[1], places[3]])
    wp = wave_agree(readings(perm), "G1")
    lin = (f0, [(F, B, g, 0.0, 0.0) for (F, B, g, b, gm) in places])
    lin_perm = (f0, [(F, B, g, 0.0, 0.0) for (F, B, g, b, gm) in [places[2], places[0], places[4], places[1], places[3]]])
    T_save = T
    T = readings(lin)
    wl = wave_agree(readings(lin_perm), "G1")
    T = T_save
    fa_rb = flow_agree(readings(TARGET, rate_blind=True))
    fa_mb = flow_agree(readings(TARGET, mix_blind=True))
    print(f"plant (a) permuted G1wave={wp:.4f} (need <0.999)")
    print(f"plant (b) linear permuted G1wave={wl:.6f} (need >=0.999999)")
    print(f"plant (c) rate-blind flow={fa_rb:.3f} (need <=0.90)")
    print(f"plant (d) mix-blind flow={fa_mb:.3f} (need <=0.95)")

    b1 = w1 >= 0.9 and w2 >= 0.9
    b2 = w12 >= 0.9 and (w2 - w22 >= 0.10 or fa - fa2 >= 0.15)
    b3 = wp < 0.999 and wl >= 0.999999 and fa_rb <= 0.90 and fa_mb <= 0.95
    print(f"B1 flow G1>=0.9 & G2>=0.9: {'PASS' if b1 else 'FAIL'} ({w1:.3f}, {w2:.3f})")
    print(f"B2 shape twin breaks: {'PASS' if b2 else 'FAIL'} (G1 {w12:.3f}, G2 gap {w2-w22:.3f}, flow gap {fa-fa2:.3f})")
    print(f"B3 plants flip: {'PASS' if b3 else 'FAIL'}")
    print(f"executed: {executed}")

    rd_e = readings(cfg); rd_s = readings(cfg2)
    write_wav("rate6_target_G1.wav", T["G1"]["wave_sig"])
    write_wav("rate6_evolved_flow_G1.wav", rd_e["G1"]["wave_sig"])
    write_wav("rate6_shapefit_G1.wav", rd_s["G1"]["wave_sig"])
    write_wav("rate6_target_G2.wav", T["G2"]["wave_sig"])
    write_wav("rate6_evolved_flow_G2.wav", rd_e["G2"]["wave_sig"])
    write_wav("rate6_shapefit_G2.wav", rd_s["G2"]["wave_sig"])
    print("tracks written")

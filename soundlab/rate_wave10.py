"""RATE waveforms v10: v9 + deterministic coordinate ascent on the
conjunctive place score inside factored search.

v10 seal (written before the run; bars/plants carried from v9
unchanged, B3 (a)-(e) included):
 Case that moved the search (v9 diag, rate10_diag.log, anchor re-read
 exact): v9 B1 FAIL (G1 0.843, G2 0.864) with per-place mins
 0.841-0.857 and G1/G2 balanced per place, so the v8 subsidy is
 removed on the place readings while final G1 stays <0.9; the v9
 falsifier fired. Diag pricing: only the place-0 oracle swap lifts
 (place0 min 0.924, final 0.878/0.922); downstream swaps do not lift
 their own place mins (0.833-0.846), so downstream readings are
 capped by compensation for evolved place 0. Place-0 F sweep peaks
 at the evolved F (710, min 0.856, the G1/G2 crossing); B->target
 (80 vs evolved 100.5) lifts place0 min to 0.873, and deterministic
 coordinate ascent on the same min score reaches 0.893 at B=79.9
 with final 0.873/0.880 on stale downstream. Mechanism restated:
 the binding constraint is evolutionary search grain on place-0
 coordinates (B first), not the score form.
 Change (search only; selection stays on flow readings, never the
 final waveform): coordinate ascent on min(G1,G2) place score after
 each place is kept in factored evolution, after each refinement
 place, and two full chain ascent passes (places 0..4 in order)
 before final readings. Ascent steps: log-scale 0.04 -> 0.002 for
 F/B, scaled additive for beta/gamma, accept >1e-4 improvement,
 g gauge-fixed. Shape baseline: coordinate refinement applied to
 each seed's best (7/21/42), best G1 kept (form-only preserved).
 B1/B2/B3 thresholds identical to v9 seal.
 Falsifier: ascent-included search still plateaus place0 min <0.9,
 or place0 min >=0.9 with B1 still FAIL -> the place-0-grain
 mechanism is wrong and the compounding/compensation account
 reopens.

--- v9 seal below, kept ---
RATE waveforms v9: conjunctive (min) place score, gauge-fixed g,
per-place F multi-start with reseed-on-plateau, joint (F,beta,gamma)
block mutations at place 0, and a G1-only coordinate-refinement
stage for the shape baseline.

v9 seal (written before the run; bars carried from v8 unchanged):
 V: places (F in [150,3600] Hz, B in [30,320] Hz, g FIXED 1.0 as a
    declared gauge, beta in [0,0.35], gamma in [0,0.7]), f0 in
    [60,300] Hz; target cut = rate_wave8.py TARGET (same world).
 G: factored evolution selected on FLOW readings only (never the
    final waveform), place score = min(G1 place reading, G2 place
    reading) where each isolation reading = 0.5*agree(v)+0.5*agree(r)
    under the v7 MAD agree procedure; 4 starts per place (seeds
    7/21/42/99, gens 90, pop 24); refinement 4 rounds (gens 60,
    pop 24), a round gaining <0.002 on a place reseeds that place
    (3 fresh starts, gens 50, kept only if min-score improves);
    place 0 mutations include joint (F,beta,gamma) block moves.
    Shape baseline: whole-config evolution on G1 final spectrum
    only (seeds 7/21/42, gens 320, pop 48, g=1), then coordinate
    refinement on G1 final spectrum only (form-only selection
    preserved; steps shrink 0.08 -> 0.005 log-scale).
 theta: refuse mix dominance beta*max|u|/S>1, |v|>50, non-finite;
    counted in executed.
 B1 flow-evolved: G1 wave>=0.9 AND G2 wave>=0.9.
 B2 shape-fit: G1 wave>=0.9 AND (G2 gap>=0.10 OR flow gap>=0.15).
 B3 plants flip: (a) permuted G1 wave<0.999; (b) linear permuted
    >=0.999999; (c) rate-blind flow<=0.90; (d) mix-blind flow<=0.95;
    (e) NEW g-gauge plant: target readings with all g=1.0 vs all
    g*3.7 agree to 6 decimal places (max abs diff <=1e-6 across
    flow, G1 wave, G2 wave readings).
 Sentinel: FFT-vs-Goertzel corr>=0.99 or refuse; executed counts >0.
 Falsifier (from RATE_WAVE_REPORT.md v9 move): conjunctive score +
 multi-start still plateaus G1<0.9 -> the selection-score/bar-form
 mismatch mechanism is wrong and reopens.

--- v8 record below, kept ---
RATE waveforms v8: factored evolution + rate-envelope modulation.

v6 case (kept, EMPIRICAL): B2 PASSED via flow gap (FLOW flow
0.867 vs SHAPE 0.540, gap 0.327; SHAPE G1 0.949) -- matching the
ordered flow across two isolations separates propagation from
form where one waveform cannot. But B1 FAILED (FLOW G1 0.880,
G2 0.771) and plant (c) FAILED: rate-blind flow 0.990. Two
mechanisms, both named:
 (1) gamma drive x = v + gamma*r/8 multiplies each place's
     spectrum by the smooth tilt (1 + gamma*(1-e^-jw)); a
     correlation of log spectra is near-blind to smooth tilts.
     The rate entered, but as a gauge-like tilt the metric
     quotients out -- v3's gauge-blindness in new dress.
 (2) Whole-config evolution on a 20-spectrum average (5 places x
     2 channels x 2 isolations) is underpowered in 26 dimensions;
     the final waveform is 1 of 20 readings, so the average can
     rise while the output lags.

v7 restatements, with cases:
- Rate enters non-smoothly: place resonance frequency is
  modulated by the rate envelope, F_t = F*(1 + gamma*env_t),
  env = per-100-sample-block RMS of r/8, clipped to [0,1],
  filter state carried across blocks (scipy lfilter zi). Rate
  envelope differs between isolations (pulse: periodic; noise:
  broadband), so modulation writes sidebands a tilt cannot.
- Metric: agree = exp(-magnitude-weighted MAD of log spectra).
  Tilt-sensitive (MAD, not correlation), valley-safe (weights
  are target magnitudes). Same procedure every reading.
- Factored evolution: propagation is compositional, so evolve
  place k selected on place-k flow readings (G1+G2, value+rate
  spectra) with places <k fixed at their evolved values; place
  k's output does not depend on places >k. f0 evolves with
  place 0. Still evolution (selection on flow readings, never
  on the final waveform), factored by the propagation structure
  itself. SHAPE baseline stays whole-config on G1 final spectrum.
- Mix and theta as v6: v' = u + beta*u^2/S, r' = ru +
  2*beta*u*ru/S, S=2; refuse mix dominance beta*max|u|/S>1,
  |v|>50, non-finite; counted. Output normalized by base-F
  white-noise RMS gain (declared from (F,B,g)).


v8 case (v7 kept, EMPIRICAL): factored evolution recovered the
target places near-exactly (686/84, 1078/100, 2420/129,
3189/200, 499/152 vs 730/80, 1090/90, 2440/120, 3200/200,
500/150; f0=110) and B3 plants all flipped (rate-blind 0.622:
the envelope carries the reading). But B1 FAILED on G1
(0.743; G2 0.935): per-place flow plateaued ~0.83 with
compensating beta/gamma pairs, and the strict harmonic G1
final reading punishes a 6% F1 error the broadband G2 reading
forgives. SHAPE never reached G1>=0.9 under the MAD metric
(best 0.666), so B2's twin premise failed at this search
budget. v8 keeps every bar and strengthens search only:
factored refinement passes (3 rounds, finer mutations) and a
stronger shape search (gens 320, pop 48, 5 seeds).

Sealed bars (before run; B1/B2 thresholds carried):
 B1 flow-evolved: G1 wave>=0.9 AND G2 wave>=0.9.
 B2 shape-fit: G1 wave>=0.9 AND (G2 gap>=0.10 OR flow gap>=0.15).
 B3 plants flip:
    (a) permuted target: G1 wave < 0.999.
    (b) linear ablation (beta=0, gamma=0): permuted >=0.999999.
    (c) rate-blind target (gamma=0): flow <=0.90.
    (d) mix-blind target (beta=0): flow <=0.95.
 Sentinel: FFT-vs-Goertzel corr>=0.99 or refuse; executed counts.
"""
import math, random, struct, wave
from pathlib import Path
import numpy as np
from scipy.signal import lfilter, lfilter_zi

SR = 8000
N = 4000
S_MIX = 2.0
BLOCK = 100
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

def resonator_coeffs(F, B, g):
    rr = math.exp(-math.pi * B / SR)
    a1 = 2 * rr * math.cos(2 * math.pi * F / SR); a2 = -rr * rr
    return [g], [1.0, -a1, -a2]

def noise_gain(F, B, g):
    b, a = resonator_coeffs(F, B, g)
    h = lfilter(b, a, np.concatenate([[1.0], np.zeros(1999)]))
    return float(np.sqrt(np.sum(h * h))) or 1.0

def run_place(place, v, r, rate_blind=False, mix_blind=False):
    F, B, g, beta, gamma = place
    ng = noise_gain(F, B, g)
    u = np.empty(N); ru = np.empty(N)
    b0, a0 = resonator_coeffs(F, B, g)
    zi_v = lfilter_zi(b0, a0) * 0.0
    zi_r = lfilter_zi(b0, a0) * 0.0
    for s in range(0, N, BLOCK):
        e = min(s + BLOCK, N)
        env = 0.0 if rate_blind else float(np.clip(np.sqrt(np.mean((r[s:e] / 8.0) ** 2)), 0.0, 1.0))
        Ft = F * (1.0 + gamma * env)
        b, a = resonator_coeffs(Ft, B, g)
        uv, zi_v = lfilter(b, a, v[s:e], zi=zi_v)
        ur, zi_r = lfilter(b, a, r[s:e], zi=zi_r)
        u[s:e] = uv / ng; ru[s:e] = ur / ng
    bb = 0.0 if mix_blind else beta
    if bb * float(np.max(np.abs(u))) / S_MIX > 1.0:
        return None
    v2 = u + bb * u * u / S_MIX
    r2 = ru + 2.0 * bb * u * ru / S_MIX
    if not np.all(np.isfinite(v2)) or float(np.max(np.abs(v2))) > 50.0:
        return None
    return v2, r2

def propagate(cfg, src, rate_blind=False, mix_blind=False, upto=None):
    executed["propagate"] += 1
    f0, places = cfg
    v, r = src
    flow = []
    for place in places[:upto]:
        res = run_place(place, v, r, rate_blind=rate_blind, mix_blind=mix_blind)
        if res is None:
            executed["refused_theta"] += 1
            return None
        v, r = res
        flow.append((v.copy(), r.copy()))
    return v, flow

WIN = np.hanning(N - 1000)
def spec(sig):
    return np.abs(np.fft.rfft(sig[1000:] * WIN))

def agree(a, b):
    la = np.log(np.maximum(a, 1e-9)); lb = np.log(np.maximum(b, 1e-9))
    w = b / (b.sum() + 1e-12)
    mad = float(np.sum(w * np.abs(la - lb)))
    return math.exp(-mad)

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

# --- factored evolution -------------------------------------------------
def place_scores(cfg_prefix, k):
    """Per-isolation place-k readings (G1, G2); (-1,-1) on refusal."""
    out = []
    for name, src in (("G1", source_pulse(cfg_prefix[0])), ("G2", SRC_G2)):
        res = propagate(cfg_prefix, src, upto=k + 1)
        if res is None:
            return (-1.0, -1.0)
        v, flow = res
        bv, br = T[name]["flow"][k]
        out.append(0.5 * agree(spec(flow[k][0]), bv) + 0.5 * agree(spec(flow[k][1]), br))
    return (out[0], out[1])

def place_reading(cfg_prefix, k):
    """v9 conjunctive place score: min(G1, G2) place reading."""
    s1, s2 = place_scores(cfg_prefix, k)
    return min(s1, s2)

def random_place(rng):
    # g fixed at 1.0: declared gauge (noise-gain normalization divides
    # g out exactly; plant (e) guards this on the target cut).
    return (rng.uniform(200, 3400), rng.uniform(40, 250), 1.0,
            rng.uniform(0.0, 0.3), rng.uniform(0.0, 0.6))

def mutate_place(p, rng, s=1.0, joint=False):
    F, B, g, beta, gamma = p
    if joint and rng.random() < 0.35:
        # joint (F, beta, gamma) block move: one shared direction, so
        # the compensating triple can cross the place-0 basin jointly.
        d = rng.gauss(0, 1.0)
        return (max(150.0, min(3600.0, F * math.exp(0.09 * s * d))),
                max(30.0, min(320.0, B * math.exp(rng.gauss(0, 0.1 * s)))),
                1.0,
                max(0.0, min(0.35, beta + 0.035 * s * d)),
                max(0.0, min(0.7, gamma + 0.055 * s * d)))
    return (max(150.0, min(3600.0, F * math.exp(rng.gauss(0, 0.09 * s)))),
            max(30.0, min(320.0, B * math.exp(rng.gauss(0, 0.1 * s)))),
            1.0,
            max(0.0, min(0.35, beta + rng.gauss(0, 0.04 * s))),
            max(0.0, min(0.7, gamma + rng.gauss(0, 0.06 * s))))

def _evolve_place(k, places, f0, gens, pop, seed):
    rng = random.Random(seed)
    if k == 0:
        cands = [(rng.uniform(80, 200), random_place(rng)) for _ in range(pop)]
    else:
        cands = [(f0, random_place(rng)) for _ in range(pop)]
    best = None
    for gen in range(gens):
        scored = []
        for (cf0, cp) in cands:
            cfg = (cf0, places + [cp])
            scored.append((place_reading(cfg, k), cf0, cp))
        scored.sort(key=lambda s: -s[0])
        best = scored[0]
        parents = scored[:6]
        cands = [(p[1], p[2]) for p in parents]
        for _ in range(pop - 6):
            pf0, pp = rng.choice(parents)[1], rng.choice(parents)[2]
            if k == 0:
                nf0 = max(60.0, min(300.0, pf0 * math.exp(rng.gauss(0, 0.05))))
                if rng.random() < 0.03:
                    nf0 = max(60.0, min(300.0, nf0 * rng.choice([0.5, 2.0])))
            else:
                nf0 = f0
            cands.append((nf0, mutate_place(pp, rng, 1.0 - gen / gens * 0.7, joint=(k == 0))))
    return best

def coordinate_ascent_place(f0, places, k):
    """Deterministic ascent on min(G1,G2) place-k score (flow-only).
    places is the full current list; only place k moves (f0 moves
    only at k=0, by the same accept rule). Returns (f0, place, min)."""
    p = list(places[k])
    def score(f0v, pv):
        trial = list(places); trial[k] = tuple(pv)
        return place_reading((f0v, trial), k)
    cur = score(f0, p)
    for scale in (0.04, 0.02, 0.01, 0.005, 0.002):
        improved = True
        while improved:
            improved = False
            if k == 0:
                for sgn in (1, -1):
                    nf0 = max(60.0, min(300.0, f0 * math.exp(sgn * scale)))
                    sc = score(nf0, p)
                    if sc > cur + 1e-4:
                        f0, cur, improved = nf0, sc, True
            for j, (lo, hi, logstep) in enumerate(((150.0, 3600.0, True), (30.0, 320.0, True),
                                                   (1.0, 1.0, False), (0.0, 0.35, False),
                                                   (0.0, 0.7, False))):
                if j == 2:
                    continue
                for sgn in (1, -1):
                    old = p[j]
                    nv = max(lo, min(hi, old * math.exp(sgn * scale))) if logstep else max(lo, min(hi, old + sgn * scale * (0.35 if j == 3 else 0.7)))
                    if nv == old:
                        continue
                    p[j] = nv
                    sc = score(f0, p)
                    if sc > cur + 1e-4:
                        cur, improved = sc, True
                    else:
                        p[j] = old
    return f0, tuple(p), cur

def evolve_factored(gens=90, pop=24, seeds=(7, 21, 42, 99)):
    f0 = None
    places = []
    for k in range(5):
        starts = []
        for seed in seeds:
            b = _evolve_place(k, places, f0, gens, pop, seed + 1000 * k)
            starts.append(b)
            s1, s2 = place_scores((b[1], places + [b[2]]), k)
            print(f"  place {k} start seed={seed}: min={b[0]:.3f} G1={s1:.3f} G2={s2:.3f} f0={b[1]:.1f} place={tuple(round(x,2) for x in b[2])}")
        best = max(starts, key=lambda s: s[0])
        f0 = best[1]
        places.append(best[2])
        f0, asc_p, asc_min = coordinate_ascent_place(f0, places, k)
        places[k] = asc_p
        s1, s2 = place_scores((f0, places), k)
        print(f"  place {k} KEPT+ASCENT: min={asc_min:.3f} G1={s1:.3f} G2={s2:.3f} f0={f0:.1f} place={tuple(round(x,2) for x in asc_p)}")
    return (f0, places)


def refine_factored(cfg, rounds=4, gens=60, pop=24, seed=99):
    rng = random.Random(seed)
    f0, places = cfg[0], list(cfg[1])
    for rnd in range(rounds):
        for k in range(5):
            before = place_reading((f0, places), k)
            cands = [(f0, places[k])]
            for _ in range(pop - 1):
                nf0 = f0
                if k == 0:
                    nf0 = max(60.0, min(300.0, f0 * math.exp(rng.gauss(0, 0.02))))
                cands.append((nf0, mutate_place(places[k], rng, 0.35)))
            best = None
            for gen in range(gens):
                scored = []
                for (cf0, cp) in cands:
                    trial = list(places); trial[k] = cp
                    scored.append((place_reading((cf0, trial), k), cf0, cp))
                scored.sort(key=lambda s: -s[0])
                best = scored[0]
                parents = scored[:6]
                cands = [(p[1], p[2]) for p in parents]
                for _ in range(pop - 6):
                    pf0, pp = rng.choice(parents)[1], rng.choice(parents)[2]
                    nf0 = pf0
                    if k == 0:
                        nf0 = max(60.0, min(300.0, pf0 * math.exp(rng.gauss(0, 0.02))))
                    cands.append((nf0, mutate_place(pp, rng, 0.35 * (1.0 - gen / gens * 0.6), joint=(k == 0))))
            f0 = best[1]; places[k] = best[2]
            f0, asc_p, asc_min = coordinate_ascent_place(f0, places, k)
            places[k] = asc_p
            best = (asc_min, f0, asc_p)
            s1, s2 = place_scores((f0, places), k)
            print(f"  refine r{rnd} place {k}: min={best[0]:.3f} G1={s1:.3f} G2={s2:.3f} f0={f0:.1f} place={tuple(round(x,2) for x in best[2])}")
            if best[0] - before < 0.002:
                # reseed-on-plateau: fresh multi-start for this place,
                # kept only if the conjunctive score improves.
                prefix = places[:k]
                starts = [_evolve_place(k, prefix, f0, 50, 24, sd + 5000 * rnd + 100 * k)
                          for sd in (7, 21, 42)]
                rb = max(starts, key=lambda s: s[0])
                if rb[0] > best[0]:
                    f0 = rb[1]; places[k] = rb[2]
                    f0, asc_p, asc_min = coordinate_ascent_place(f0, places, k)
                    places[k] = asc_p
                    s1, s2 = place_scores((f0, places), k)
                    print(f"  reseed r{rnd} place {k}: KEPT+ASCENT min={asc_min:.3f} G1={s1:.3f} G2={s2:.3f} f0={f0:.1f} place={tuple(round(x,2) for x in asc_p)}")
                else:
                    print(f"  reseed r{rnd} place {k}: no improvement (best reseed min={rb[0]:.3f} <= {best[0]:.3f})")
    return (f0, places)

# --- shape baseline (whole-config, G1 final only) -----------------------
def random_cfg(rng):
    return (rng.uniform(80, 200), [random_place(rng) for _ in range(5)])

def mutate_cfg(cfg, rng, s=1.0):
    f0, places = cfg
    f0 = max(60.0, min(300.0, f0 * math.exp(rng.gauss(0, 0.05 * s))))
    if rng.random() < 0.03:
        f0 = max(60.0, min(300.0, f0 * rng.choice([0.5, 2.0])))
    new = [mutate_place(p, rng, s) for p in places]
    if rng.random() < 0.1:
        rng.shuffle(new)
    return (f0, new)

def evolve_shape(gens=320, pop=48, seed=7):
    rng = random.Random(seed)
    population = [random_cfg(rng) for _ in range(pop)]
    best = None
    for gen in range(gens):
        scored = []
        for cfg in population:
            rd = readings(cfg)
            if rd is None:
                scored.append((-1.0, -1.0, -1.0, -1.0, cfg)); continue
            scored.append((wave_agree(rd, "G1"), flow_agree(rd),
                           wave_agree(rd, "G1"), wave_agree(rd, "G2"), cfg))
        scored.sort(key=lambda s: -s[0])
        best = scored[0]
        parents = [s[4] for s in scored[:8]]
        population = parents + [mutate_cfg(rng.choice(parents), rng, 1.0 - gen / gens * 0.7)
                                for _ in range(pop - 8)]
    return best

def coordinate_refine_shape(cfg):
    """G1-only coordinate refinement (form-only selection preserved):
    score is the G1 final spectrum agreement and nothing else."""
    def score(c):
        rd = readings(c)
        return -1.0 if rd is None else wave_agree(rd, "G1")
    f0, places = cfg[0], [list(p) for p in cfg[1]]
    best = score((f0, [tuple(p) for p in places]))
    print(f"  coord-refine start G1={best:.3f}")
    for scale in (0.08, 0.04, 0.02, 0.01, 0.005):
        improved = True
        while improved:
            improved = False
            # f0 coordinate
            for sgn in (1, -1):
                nf0 = max(60.0, min(300.0, f0 * math.exp(sgn * scale)))
                sc = score((nf0, [tuple(p) for p in places]))
                if sc > best + 1e-4:
                    f0, best, improved = nf0, sc, True
            for k in range(5):
                for j, (lo, hi, logstep) in enumerate(((150.0, 3600.0, True), (30.0, 320.0, True),
                                                       (1.0, 1.0, False), (0.0, 0.35, False),
                                                       (0.0, 0.7, False))):
                    if j == 2:
                        continue  # g gauge-fixed
                    for sgn in (1, -1):
                        old = places[k][j]
                        if logstep:
                            nv = max(lo, min(hi, old * math.exp(sgn * scale)))
                        else:
                            nv = max(lo, min(hi, old + sgn * scale * (0.35 if j == 3 else 0.7)))
                        if nv == old:
                            continue
                        places[k][j] = nv
                        sc = score((f0, [tuple(p) for p in places]))
                        if sc > best + 1e-4:
                            best, improved = sc, True
                        else:
                            places[k][j] = old
        print(f"  coord-refine scale={scale}: G1={best:.3f} f0={f0:.1f}")
    return (f0, [tuple(p) for p in places]), best

def write_wav(name, samples):
    m = max(abs(s) for s in samples) or 1.0
    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(s / m * 28000)) for s in samples))

if __name__ == "__main__":
    gc = goertzel_check()
    print(f"sentinel FFT-vs-Goertzel corr={gc:.4f} (need >=0.99)")
    assert gc >= 0.99, "spectrum routes disagree -- refuse run"

    print("=== factored FLOW evolution (min(G1,G2) place score, 4 starts, ascent) ===")
    cfg = evolve_factored()
    cfg = refine_factored(cfg)
    f0c, placesc = cfg[0], list(cfg[1])
    for chain in range(2):
        for k in range(5):
            f0c, asc_p, asc_min = coordinate_ascent_place(f0c, placesc, k)
            placesc[k] = asc_p
            s1, s2 = place_scores((f0c, placesc), k)
            print(f"  chain ascent {chain} place {k}: min={asc_min:.3f} G1={s1:.3f} G2={s2:.3f} place={tuple(round(x,2) for x in asc_p)}")
    cfg = (f0c, placesc)
    rd = readings(cfg)
    fa, w1, w2 = flow_agree(rd), wave_agree(rd, "G1"), wave_agree(rd, "G2")
    print(f"FLOW: flow={fa:.3f} G1wave={w1:.3f} G2wave={w2:.3f} f0={cfg[0]:.1f} places={[(round(F), round(B), round(g,2), round(b,2), round(gm,2)) for F,B,g,b,gm in cfg[1]]}")
    print(f"FLOW full precision: f0={cfg[0]!r} places={cfg[1]!r}")

    print("=== shape-fit baseline (G1 final spectrum only) ===")
    best_shape = None
    cfg2 = None
    for seed in (7, 21, 42):
        r = evolve_shape(seed=seed)
        print(f"shape seed {seed}: flow={r[1]:.3f} G1={r[2]:.3f} G2={r[3]:.3f} f0={r[4][0]:.1f}")
        c_ref, g1_ref = coordinate_refine_shape(r[4])
        print(f"shape seed {seed} after coord refine: G1={g1_ref:.3f}")
        if best_shape is None or g1_ref > best_shape[0]:
            best_shape = (g1_ref,)
            cfg2 = c_ref
    rd2 = readings(cfg2)
    fa2, w12, w22 = flow_agree(rd2), wave_agree(rd2, "G1"), wave_agree(rd2, "G2")
    print(f"SHAPE best (after coord refine): flow={fa2:.3f} G1wave={w12:.3f} G2wave={w22:.3f} f0={cfg2[0]:.1f} places={[(round(F), round(B), round(g,2), round(b,2), round(gm,2)) for F,B,g,b,gm in cfg2[1]]}")
    print(f"SHAPE full precision: f0={cfg2[0]!r} places={cfg2[1]!r}")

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
    # plant (e) g-gauge: target readings invariant under g -> g*3.7
    t_g1 = (f0, [(F, B, 1.0, b, gm) for (F, B, g, b, gm) in places])
    t_g37 = (f0, [(F, B, g * 3.7, b, gm) for (F, B, g, b, gm) in places])
    r_g1, r_g37 = readings(t_g1), readings(t_g37)
    gdiff = max(abs(flow_agree(r_g1) - flow_agree(r_g37)),
                abs(wave_agree(r_g1, "G1") - wave_agree(r_g37, "G1")),
                abs(wave_agree(r_g1, "G2") - wave_agree(r_g37, "G2")))
    print(f"plant (a) permuted G1wave={wp:.4f} (need <0.999)")
    print(f"plant (b) linear permuted G1wave={wl:.6f} (need >=0.999999)")
    print(f"plant (c) rate-blind flow={fa_rb:.3f} (need <=0.90)")
    print(f"plant (d) mix-blind flow={fa_mb:.3f} (need <=0.95)")
    print(f"plant (e) g-gauge max reading diff={gdiff:.3e} (need <=1e-6)")

    b1 = w1 >= 0.9 and w2 >= 0.9
    b2 = w12 >= 0.9 and (w2 - w22 >= 0.10 or fa - fa2 >= 0.15)
    b3 = wp < 0.999 and wl >= 0.999999 and fa_rb <= 0.90 and fa_mb <= 0.95 and gdiff <= 1e-6
    print(f"B1 flow G1>=0.9 & G2>=0.9: {'PASS' if b1 else 'FAIL'} ({w1:.3f}, {w2:.3f})")
    print(f"B2 shape twin breaks: {'PASS' if b2 else 'FAIL'} (G1 {w12:.3f}, G2 gap {w2-w22:.3f}, flow gap {fa-fa2:.3f})")
    print(f"B3 plants flip (a-e): {'PASS' if b3 else 'FAIL'}")
    assert executed["propagate"] > 0 and executed["flow_reads"] > 0, "executed counts zero -- vacuous run"
    print(f"executed: {executed}")

    rd_s = readings(cfg2)
    write_wav("rate10_target_G1.wav", T["G1"]["wave_sig"])
    write_wav("rate10_evolved_flow_G1.wav", rd["G1"]["wave_sig"])
    write_wav("rate10_shapefit_G1.wav", rd_s["G1"]["wave_sig"])
    write_wav("rate10_target_G2.wav", T["G2"]["wave_sig"])
    write_wav("rate10_evolved_flow_G2.wav", rd["G2"]["wave_sig"])
    write_wav("rate10_shapefit_G2.wav", rd_s["G2"]["wave_sig"])
    print("tracks written")

"""RATE waveforms v12: swap moves + joint (B, beta, gamma) block
ascent in the form-only twin hunt (B2 separation test).

v12 seal (written and committed before the run, 2026-12-17):
 Case that moved the search (v11, sealed 3d745f1, result f1d2aaa,
 rate11_run.log): factored form-only hunt reached G1 0.857, B2
 premise fails again; sealed falsifier fired. Mechanism priced
 EMPIRICAL: the form-only best is a permuted carrier assignment
 (774 resonance in slot 2, 1073 in slot 0) held by beta/gamma
 compensation at bounds (place 2 beta 0.35, gamma 0.7); per-place
 G1 readings 0.369/0.192/0.776/0.729/0.854 while the final G1
 spectrum reads 0.857; G2 gap 0.322, flow gap 0.440 against the
 flow reference; reordering places into target slots drops G1 to
 0.531; coordinate ascent from the reordered config stalls at
 0.8795. The final G1 spectrum quotients out B/beta/gamma
 trade-offs that G2 and flow price. James's call 2026-12-17:
 v12 = swap moves + joint (B, beta, gamma) block ascent — the two
 move families the v11 mechanism says were missing (permutation
 moves, and compensation directions climbable jointly rather than
 coordinate-wise).
 V: same cut as v10/v11 (places F in [150,3600], B in [30,320],
    g FIXED 1.0 gauge, beta in [0,0.35], gamma in [0,0.7],
    f0 in [60,300]); target = rate_wave10 TARGET (same world).
    FLOW reference for B2 gaps = v10 flow-evolved config at full
    precision (rate10_run.log line 74), as in v11. Anchor:
    readings(FLOW_REF) must reproduce flow 0.952, G1 0.952,
    G2 0.951 within 0.001 or the run refuses.
 G (form-only hunt): selection reads ONLY the final G1 spectrum
    agreement (g1_score, v11 procedure unchanged: propagate under
    source_pulse(f0), MAD agree of final spectrum against target
    G1 wave). No G2 reading, no place-flow reading, no waveform
    reading, no target parameter value enters selection or start
    construction at any stage. New move families, all selected
    on g1_score alone:
    (a) JOINT BLOCK ASCENT per place over (B, beta, gamma):
        pattern search in normalised coordinates
        x = (ln B, beta/0.35, gamma/0.7) over all 26 nonzero
        directions in {-1,0,1}^3 (axes included), scales
        0.16..0.002, accept on improvement > 1e-4; F coordinate
        moves and f0 moves (k=0 only) retained from v11 ascent.
    (b) JOINT MUTATION in place evolution: with prob 0.4, mutate
        (B, beta, gamma) along one shared gaussian direction
        (correlated compensation move), else v11 mutation.
    (c) SWAP PHASE: for each of the 10 place pairs (i<j), swap
        the two full parameter blocks, run joint block ascent on
        places i and j, score; keep the best swap only if the
        post-ascent score improves the current best by > 1e-4;
        repeat up to 3 swap rounds. (Bare swap without re-ascent
        is not the move: v11 priced bare reorder at 0.531, so the
        swap must be allowed to re-settle its compensation.)
    Starts: v11 twin (rate11_twin.json, form-only produced),
    v10 shape-best (rate10_run.log line 101), whole-config G1
    evolution seeds 7/21/42 (v11 procedure), random configs
    seeds 101/202. Per start: 3 rounds of {per-place evolution
    (pop 24, gens 60) + joint block ascent}, swap phase after
    each round. Global best by g1_score kept. Final: whole-config
    joint refinement {per-place joint ascent; swap phase} until
    no improvement > 1e-4 or 4 iterations. The flow-evolved
    config and the target are never starts and never enter
    selection; no target-F-based reordering is used anywhere in
    the hunt (reorder appears only as a post-freeze diagnostic).
    Memoisation only: noise_gain, source_pulse and g1_score are
    cached on exact float keys; cached values are bit-identical
    to recomputation (same deterministic functions), verified by
    the FLOW_REF anchor re-read before the hunt.
 theta: same refusals as v10/v11 (mix dominance, |v|>50,
    non-finite), counted in executed; refusal scores -1.
 B1 (regression anchor, procedure unchanged from v10): fresh
    factored flow evolution (evolve_factored + refine_factored +
    2 chain-ascent passes, min(G1,G2) place score); B1 PASS iff
    G1 wave >= 0.9 AND G2 wave >= 0.9 (conjunctive).
 B2 (thresholds identical to v8/v9/v10/v11 seals): twin G1
    wave >= 0.9 AND (FLOW_REF G2 - twin G2 >= 0.10 OR FLOW_REF
    flow - twin flow >= 0.15), gaps computed after the twin is
    frozen, through the v10 readings/flow_agree/wave_agree
    procedures.
 B3 plants (a)-(e) unchanged from v10: (a) permuted target G1
    wave < 0.999; (b) linear permuted G1 wave >= 0.999999;
    (c) rate-blind flow <= 0.90; (d) mix-blind flow <= 0.95;
    (e) g-gauge max reading diff <= 1e-6.
 Twin plants (from v11, must flip or reported as finding):
    (t1) witness g1_score(TARGET) >= 0.999999;
    (t2) refusal g1_score(permuted TARGET [2,0,4,1,3]) < 0.999;
    (t3) twin order g1_score(permuted twin) <= twin G1 - 0.02;
    (t4) leakage g1_score(twin) bit-identical with G2 target
         wave zeroed.
 Sentinel: FFT-vs-Goertzel corr >= 0.99 or refuse; executed
    propagate and flow_reads counts > 0 or refuse.
 Falsifier: if swap + joint ascent still cannot reach G1 >= 0.9
    form-only at this budget, the invisibility mechanism is
    confirmed at stronger strength: the G1 spectrum quotients
    out the paying coordinates structurally, not merely at
    search grain — because v12's moves are exactly the families
    (permutation, joint compensation) whose absence v11 priced.
    If it DOES reach >= 0.9, the B2 premise finally holds and
    the gaps decide separation: gaps over bars -> separation
    PASS on this cut; gaps under bars -> separation weakens (a
    form-only twin also matches G2/flow within bars).
 Post-freeze diagnostics (never selection): per-place readings;
    permuted-vs-aligned classification by nearest target F;
    aligned-reorder + joint ascent probe pricing whether the
    aligned basin reaches 0.9 when order is given for free.
"""
import json, math, random, struct, wave
from pathlib import Path
import importlib.util

_here = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("rate_wave10", _here / "rate_wave10.py")
rw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rw)

TARGET = rw.TARGET
T = rw.T
executed = rw.executed

FLOW_REF = (110.00202895825866, [(749.7814946562365, 74.83916589059481, 1.0, 0.15991971107263198, 0.2508707040630645), (1092.099413569938, 93.88723032917534, 1.0, 0.15232496710696594, 0.19293598740751175), (2429.506100260774, 121.79618953081952, 1.0, 0.22308605851528784, 0.41419308196689175), (3210.7805197116145, 205.67150532168768, 1.0, 0.03398595619229908, 0.08934028067926184), (497.9381845180409, 149.58061967066453, 1.0, 0.2004510107542399, 0.244251230535247)])
V10_SHAPE_BEST = (109.99942261027859, [(1072.6897199477896, 105.64694794695905, 1.0, 0.09184648060230638, 0.15561090047537102), (2553.744146486019, 282.0362257016299, 1.0, 0.3489821340402739, 0.7), (778.9698223345735, 62.426154825553446, 1.0, 0.0038567642054410933, 0.5768563234556312), (2876.3786932242297, 122.34024500793026, 1.0, 0.31533287598006815, 0.5404103305961729), (519.3459528007799, 61.564982403459126, 1.0, 0.0749895537791561, 0.0)])
_d11 = json.loads((_here / "rate11_twin.json").read_text())
V11_TWIN = (_d11["f0"], [tuple(p) for p in _d11["places"]])

# --- memoisation (bit-identical; verified by anchor) -------------------
_ng_cache = {}
_ng_orig = rw.noise_gain
def _noise_gain_cached(F, B, g):
    key = (F, B, g)
    if key not in _ng_cache:
        _ng_cache[key] = _ng_orig(F, B, g)
    return _ng_cache[key]
rw.noise_gain = _noise_gain_cached

_pulse_cache = {}
_pulse_orig = rw.source_pulse
def _source_pulse_cached(f0):
    if f0 not in _pulse_cache:
        _pulse_cache[f0] = _pulse_orig(f0)
    return _pulse_cache[f0]
rw.source_pulse = _source_pulse_cached

_g1_cache = {}
def g1_score(cfg):
    """Form-only selection score: final G1 spectrum agreement only."""
    key = (cfg[0], tuple(cfg[1]))
    if key in _g1_cache:
        return _g1_cache[key]
    res = rw.propagate(cfg, rw.source_pulse(cfg[0]))
    if res is None:
        _g1_cache[key] = -1.0
        return -1.0
    w, _flow = res
    s = rw.agree(rw.spec(w), T["G1"]["wave"])
    _g1_cache[key] = s
    return s

DIRS26 = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)
          if (a, b, c) != (0, 0, 0)]

def joint_ascent_place(f0, places, k, scales=(0.16, 0.08, 0.04, 0.02, 0.01, 0.005, 0.002)):
    """Joint (B,beta,gamma) block pattern search + F/f0 coordinates,
    selected on g1_score alone. Returns (f0, place, score)."""
    p = list(places[k])
    def score(f0v, pv):
        trial = list(places); trial[k] = tuple(pv)
        return g1_score((f0v, trial))
    cur = score(f0, p)
    for scale in scales:
        improved = True
        while improved:
            improved = False
            # joint (B, beta, gamma) directions
            for d in DIRS26:
                cand = list(p)
                cand[1] = max(30.0, min(320.0, p[1] * math.exp(d[0] * scale)))
                cand[3] = max(0.0, min(0.35, p[3] + d[1] * scale * 0.35))
                cand[4] = max(0.0, min(0.7, p[4] + d[2] * scale * 0.7))
                if cand == p:
                    continue
                sc = score(f0, cand)
                if sc > cur + 1e-4:
                    p, cur, improved = cand, sc, True
            # F coordinate
            for sgn in (1, -1):
                cand = list(p)
                cand[0] = max(150.0, min(3600.0, p[0] * math.exp(sgn * scale)))
                if cand[0] == p[0]:
                    continue
                sc = score(f0, cand)
                if sc > cur + 1e-4:
                    p, cur, improved = cand, sc, True
            # f0 coordinate at k=0
            if k == 0:
                for sgn in (1, -1):
                    nf0 = max(60.0, min(300.0, f0 * math.exp(sgn * scale)))
                    if nf0 == f0:
                        continue
                    sc = score(nf0, p)
                    if sc > cur + 1e-4:
                        f0, cur, improved = nf0, sc, True
    return f0, tuple(p), cur

def swap_phase(f0, places, label="", max_rounds=3):
    """Try all 10 swaps, each followed by joint ascent on the two
    swapped places; keep the best improving swap; repeat."""
    places = list(places)
    cur = g1_score((f0, places))
    for rnd in range(max_rounds):
        best = None
        for i in range(5):
            for j in range(i + 1, 5):
                trial = list(places)
                trial[i], trial[j] = trial[j], trial[i]
                tf0 = f0
                for k in (i, j):
                    tf0, tp, _ = joint_ascent_place(tf0, trial, k,
                                                    scales=(0.08, 0.04, 0.02, 0.01, 0.005))
                    trial[k] = tp
                sc = g1_score((tf0, trial))
                if best is None or sc > best[0]:
                    best = (sc, tf0, trial, (i, j))
        if best is not None and best[0] > cur + 1e-4:
            cur, f0, places = best[0], best[1], best[2]
            print(f"    {label} swap r{rnd}: swap {best[3]} kept, G1={cur:.4f}")
        else:
            print(f"    {label} swap r{rnd}: no improving swap (best {best[0]:.4f} <= {cur:.4f})")
            break
    return f0, places, cur

def mutate_place_v12(p, rng, s=1.0):
    """Joint (B,beta,gamma) shared-direction mutation with prob 0.4,
    else v11 mutation (rw.mutate_place)."""
    if rng.random() < 0.4:
        F, B, g, beta, gamma = p
        d = rng.gauss(0, 1.0)
        return (max(150.0, min(3600.0, F * math.exp(rng.gauss(0, 0.09 * s)))),
                max(30.0, min(320.0, B * math.exp(0.10 * s * d))),
                1.0,
                max(0.0, min(0.35, beta + 0.04 * s * d)),
                max(0.0, min(0.7, gamma + 0.06 * s * d)))
    return rw.mutate_place(p, rng, s)

def evolve_place_g1(f0, places, k, gens=60, pop=24, seed=7):
    rng = random.Random(seed)
    cands = [(f0, places[k])]
    for _ in range(pop - 1):
        nf0 = f0
        if k == 0:
            nf0 = max(60.0, min(300.0, f0 * math.exp(rng.gauss(0, 0.05))))
        cands.append((nf0, mutate_place_v12(places[k], rng, 0.6)))
    best = None
    for gen in range(gens):
        scored = []
        for (cf0, cp) in cands:
            trial = list(places); trial[k] = cp
            scored.append((g1_score((cf0, trial)), cf0, cp))
        scored.sort(key=lambda s: -s[0])
        best = scored[0]
        parents = scored[:6]
        cands = [(p[1], p[2]) for p in parents]
        for _ in range(pop - 6):
            pf0, pp = rng.choice(parents)[1], rng.choice(parents)[2]
            nf0 = pf0
            if k == 0:
                nf0 = max(60.0, min(300.0, pf0 * math.exp(rng.gauss(0, 0.03))))
            cands.append((nf0, mutate_place_v12(pp, rng, 0.6 * (1.0 - gen / gens * 0.6))))
    return best

def evolve_whole_g1(gens=320, pop=48, seed=7):
    rng = random.Random(seed)
    population = [rw.random_cfg(rng) for _ in range(pop)]
    best = None
    for gen in range(gens):
        scored = [(g1_score(cfg), cfg) for cfg in population]
        scored.sort(key=lambda s: -s[0])
        best = scored[0]
        parents = [s[1] for s in scored[:8]]
        population = parents + [rw.mutate_cfg(rng.choice(parents), rng, 1.0 - gen / gens * 0.7)
                                for _ in range(pop - 8)]
    return best

def hunt_v12(cfg, label, rounds=3):
    f0, places = cfg[0], list(cfg[1])
    cur = g1_score((f0, places))
    print(f"  start {label}: G1={cur:.4f}")
    for rnd in range(rounds):
        for k in range(5):
            b = evolve_place_g1(f0, places, k, seed=1000 * rnd + 100 * k + len(label))
            if b[0] > cur:
                f0 = b[1]; places[k] = b[2]; cur = b[0]
            f0, asc_p, asc_sc = joint_ascent_place(f0, places, k)
            places[k] = asc_p
            if asc_sc > cur:
                cur = asc_sc
            print(f"    {label} r{rnd} place {k}: G1={cur:.4f} f0={f0:.1f} place={tuple(round(x,2) for x in places[k])}")
        f0, places, cur = swap_phase(f0, places, label=f"{label} r{rnd}")
    return (f0, places), cur

def refine_v12(cfg):
    f0, places = cfg[0], list(cfg[1])
    cur = g1_score((f0, places))
    print(f"  refine start G1={cur:.4f}")
    for it in range(4):
        prev = cur
        for k in range(5):
            f0, asc_p, asc_sc = joint_ascent_place(f0, places, k)
            places[k] = asc_p
            if asc_sc > cur:
                cur = asc_sc
        f0, places, cur = swap_phase(f0, places, label=f"refine it{it}")
        print(f"  refine it{it}: G1={cur:.4f} f0={f0:.1f}")
        if cur - prev <= 1e-4:
            break
    return (f0, places), cur

def write_wav(name, samples):
    m = max(abs(s) for s in samples) or 1.0
    with wave.open(str(_here / name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rw.SR)
        w.writeframes(b"".join(struct.pack("<h", int(s / m * 28000)) for s in samples))

if __name__ == "__main__":
    gc = rw.goertzel_check()
    print(f"sentinel FFT-vs-Goertzel corr={gc:.4f} (need >=0.99)")
    assert gc >= 0.99, "spectrum routes disagree -- refuse run"

    rd_ref = rw.readings(FLOW_REF)
    ref_flow, ref_g1, ref_g2 = rw.flow_agree(rd_ref), rw.wave_agree(rd_ref, "G1"), rw.wave_agree(rd_ref, "G2")
    print(f"anchor FLOW_REF re-read: flow={ref_flow:.3f} G1={ref_g1:.3f} G2={ref_g2:.3f} (need 0.952/0.952/0.951 +-0.001)")
    assert abs(ref_flow - 0.952) <= 0.001 and abs(ref_g1 - 0.952) <= 0.001 and abs(ref_g2 - 0.951) <= 0.001, "FLOW_REF anchor mismatch -- refuse run"

    print("=== B1 regression: fresh factored FLOW evolution (v10 procedure) ===")
    cfg_b1 = rw.evolve_factored()
    cfg_b1 = rw.refine_factored(cfg_b1)
    f0c, placesc = cfg_b1[0], list(cfg_b1[1])
    for chain in range(2):
        for k in range(5):
            f0c, asc_p, asc_min = rw.coordinate_ascent_place(f0c, placesc, k)
            placesc[k] = asc_p
            s1, s2 = rw.place_scores((f0c, placesc), k)
            print(f"  chain ascent {chain} place {k}: min={asc_min:.3f} G1={s1:.3f} G2={s2:.3f} place={tuple(round(x,2) for x in asc_p)}")
    cfg_b1 = (f0c, placesc)
    rd_b1 = rw.readings(cfg_b1)
    b1_flow, b1_g1, b1_g2 = rw.flow_agree(rd_b1), rw.wave_agree(rd_b1, "G1"), rw.wave_agree(rd_b1, "G2")
    b1 = b1_g1 >= 0.9 and b1_g2 >= 0.9
    print(f"B1 FLOW (fresh): flow={b1_flow:.3f} G1={b1_g1:.3f} G2={b1_g2:.3f} f0={cfg_b1[0]:.1f} places={[(round(F), round(B), round(g,2), round(b,2), round(gm,2)) for F,B,g,b,gm in cfg_b1[1]]}")
    print(f"B1 FLOW full precision: f0={cfg_b1[0]!r} places={cfg_b1[1]!r}")
    print(f"B1 flow G1>=0.9 & G2>=0.9: {'PASS' if b1 else 'FAIL'} ({b1_g1:.3f}, {b1_g2:.3f})")

    print("=== form-only twin hunt v2 (swap + joint block ascent; selection: final G1 spectrum only) ===")
    starts = [("v11twin", V11_TWIN), ("v10shape", V10_SHAPE_BEST)]
    for seed in (7, 21, 42):
        b = evolve_whole_g1(seed=seed)
        print(f"whole-G1 evolution seed {seed}: G1={b[0]:.4f}")
        starts.append((f"evol{seed}", b[1]))
    for seed in (101, 202):
        starts.append((f"rand{seed}", rw.random_cfg(random.Random(seed))))

    global_best = None
    for label, cfg0 in starts:
        cfg_h, sc_h = hunt_v12(cfg0, label)
        print(f"  start {label} hunted: G1={sc_h:.4f}")
        if global_best is None or sc_h > global_best[0]:
            global_best = (sc_h, cfg_h)

    twin, twin_g1 = refine_v12(global_best[1])
    print(f"TWIN frozen: G1={twin_g1:.4f} f0={twin[0]:.1f} places={[(round(F), round(B), round(g,2), round(b,2), round(gm,2)) for F,B,g,b,gm in twin[1]]}")
    print(f"TWIN full precision: f0={twin[0]!r} places={twin[1]!r}")

    rd = rw.readings(twin)
    t_flow, t_g1, t_g2 = rw.flow_agree(rd), rw.wave_agree(rd, "G1"), rw.wave_agree(rd, "G2")
    print(f"TWIN readings (post-freeze procedures): flow={t_flow:.4f} G1wave={t_g1:.4f} G2wave={t_g2:.4f}")
    print(f"gaps vs FLOW_REF: G2 gap={ref_g2 - t_g2:.4f} (bar >=0.10), flow gap={ref_flow - t_flow:.4f} (bar >=0.15)")
    print(f"gaps vs fresh B1: G2 gap={b1_g2 - t_g2:.4f}, flow gap={b1_flow - t_flow:.4f}")

    print("per-place readings (G1/G2 place scores, v10 procedure):")
    for k in range(5):
        s1, s2 = rw.place_scores(twin, k)
        r1, r2 = rw.place_scores(FLOW_REF, k)
        print(f"  place {k}: twin G1={s1:.3f} G2={s2:.3f} | flowref G1={r1:.3f} G2={r2:.3f} | twin place={tuple(round(x,2) for x in twin[1][k])} target={TARGET[1][k]}")

    # post-freeze diagnostics: aligned vs permuted; reorder probe
    tgtF = [p[0] for p in TARGET[1]]
    mapping = []
    used = set()
    for k in range(5):
        cand = sorted(range(5), key=lambda j: abs(math.log(twin[1][k][0] / tgtF[j])))
        j = next(c for c in cand if c not in used)
        used.add(j); mapping.append(j)
    print(f"diagnostic nearest-F slot mapping (twin slot -> target slot): {mapping} "
          f"({'ALIGNED' if mapping == [0,1,2,3,4] else 'PERMUTED'})")
    reordered = [None] * 5
    for k in range(5):
        reordered[mapping[k]] = twin[1][k]
    re_cfg = (twin[0], reordered)
    re_g1_bare = g1_score(re_cfg)
    rf0, rplaces = re_cfg[0], list(re_cfg[1])
    for k in range(5):
        rf0, rp, _ = joint_ascent_place(rf0, rplaces, k)
        rplaces[k] = rp
    rf0, rplaces, re_g1 = swap_phase(rf0, rplaces, label="reorder-probe")
    rd_re = rw.readings((rf0, rplaces))
    print(f"diagnostic reorder probe: bare reordered G1={re_g1_bare:.4f}; after joint ascent+swaps G1={re_g1:.4f} "
          f"G2={rw.wave_agree(rd_re,'G2'):.4f} flow={rw.flow_agree(rd_re):.4f} (diagnostic only, not selection)")

    # B3 plants (a)-(e), v10 procedure
    f0t, placest = TARGET
    perm = (f0t, [placest[2], placest[0], placest[4], placest[1], placest[3]])
    wp = rw.wave_agree(rw.readings(perm), "G1")
    lin = (f0t, [(F, B, g, 0.0, 0.0) for (F, B, g, b, gm) in placest])
    lin_perm = (f0t, [(F, B, g, 0.0, 0.0) for (F, B, g, b, gm) in [placest[2], placest[0], placest[4], placest[1], placest[3]]])
    T_save = rw.T
    rw.T = rw.readings(lin)
    wl = rw.wave_agree(rw.readings(lin_perm), "G1")
    rw.T = T_save
    fa_rb = rw.flow_agree(rw.readings(TARGET, rate_blind=True))
    fa_mb = rw.flow_agree(rw.readings(TARGET, mix_blind=True))
    t_g1c = (f0t, [(F, B, 1.0, b, gm) for (F, B, g, b, gm) in placest])
    t_g37 = (f0t, [(F, B, g * 3.7, b, gm) for (F, B, g, b, gm) in placest])
    r_g1, r_g37 = rw.readings(t_g1c), rw.readings(t_g37)
    gdiff = max(abs(rw.flow_agree(r_g1) - rw.flow_agree(r_g37)),
                abs(rw.wave_agree(r_g1, "G1") - rw.wave_agree(r_g37, "G1")),
                abs(rw.wave_agree(r_g1, "G2") - rw.wave_agree(r_g37, "G2")))
    print(f"plant (a) permuted G1wave={wp:.4f} (need <0.999)")
    print(f"plant (b) linear permuted G1wave={wl:.6f} (need >=0.999999)")
    print(f"plant (c) rate-blind flow={fa_rb:.3f} (need <=0.90)")
    print(f"plant (d) mix-blind flow={fa_mb:.3f} (need <=0.95)")
    print(f"plant (e) g-gauge max reading diff={gdiff:.3e} (need <=1e-6)")
    b3 = wp < 0.999 and wl >= 0.999999 and fa_rb <= 0.90 and fa_mb <= 0.95 and gdiff <= 1e-6

    # twin plants (t1)-(t4), v11 procedure
    perm_twin = (twin[0], [twin[1][2], twin[1][0], twin[1][4], twin[1][1], twin[1][3]])
    t1 = g1_score(TARGET)
    t2 = g1_score(perm)
    t3 = g1_score(perm_twin)
    g2wave_save = T["G2"]["wave"].copy()
    T["G2"]["wave"] = T["G2"]["wave"] * 0.0
    t4 = g1_score(twin)
    T["G2"]["wave"] = g2wave_save
    print(f"twin plant (t1) witness g1_score(TARGET)={t1:.6f} (need >=0.999999)")
    print(f"twin plant (t2) refusal g1_score(permuted TARGET)={t2:.4f} (need <0.999)")
    print(f"twin plant (t3) twin order g1_score(permuted twin)={t3:.4f} (need <= twin G1 - 0.02 = {twin_g1 - 0.02:.4f})")
    print(f"twin plant (t4) leakage g1_score(twin) with G2 zeroed={t4:.6f} vs twin G1={twin_g1:.6f} (need bit-identical)")
    twin_plants = t1 >= 0.999999 and t2 < 0.999 and t3 <= twin_g1 - 0.02 and t4 == twin_g1

    b2 = twin_g1 >= 0.9 and (ref_g2 - t_g2 >= 0.10 or ref_flow - t_flow >= 0.15)
    print(f"B1: {'PASS' if b1 else 'FAIL'} (G1 {b1_g1:.3f}, G2 {b1_g2:.3f})")
    print(f"B2 shape twin breaks: {'PASS' if b2 else 'FAIL'} (twin G1 {twin_g1:.4f}, G2 gap {ref_g2 - t_g2:.4f}, flow gap {ref_flow - t_flow:.4f})")
    print(f"B3 plants (a-e): {'PASS' if b3 else 'FAIL'}")
    print(f"TWIN PLANTS (t1-t4): {'PASS' if twin_plants else 'FAIL'}")
    assert executed["propagate"] > 0 and executed["flow_reads"] > 0, "executed counts zero -- vacuous run"
    print(f"executed: {executed}")
    print(f"cache sizes: noise_gain={len(_ng_cache)} pulse={len(_pulse_cache)} g1={len(_g1_cache)}")

    (_here / "rate12_twin.json").write_text(json.dumps(
        {"f0": twin[0], "places": [list(p) for p in twin[1]],
         "g1": twin_g1, "g2": t_g2, "flow": t_flow,
         "ref_g1": ref_g1, "ref_g2": ref_g2, "ref_flow": ref_flow,
         "b1": b1, "b1_g1": b1_g1, "b1_g2": b1_g2, "b1_flow": b1_flow,
         "b1_cfg": {"f0": cfg_b1[0], "places": [list(p) for p in cfg_b1[1]]},
         "b2": b2, "b3": b3, "twin_plants": twin_plants,
         "mapping": mapping}, indent=2))
    write_wav("rate12_twin_G1.wav", rd["G1"]["wave_sig"])
    write_wav("rate12_twin_G2.wav", rd["G2"]["wave_sig"])
    write_wav("rate12_flow_G1.wav", rd_b1["G1"]["wave_sig"])
    write_wav("rate12_flow_G2.wav", rd_b1["G2"]["wave_sig"])
    print("twin + flow configs and tracks written")

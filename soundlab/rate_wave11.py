"""RATE waveforms v11: factored form-only twin hunt (B2 separation test).

v11 seal (written and committed before the run, 2026-12-17):
 Case that moved the search (v10, sealed 5dedb7e, run log
 rate10_run.log): B1 PASS (flow-evolved G1 0.952, G2 0.951);
 B2 FAIL on premise again: whole-config form-only search reached
 G1 0.812 after coordinate refinement, so no G1>=0.9 twin was
 produced at that budget and separation stayed OPEN. A G1>=0.9
 config exists on this cut, witnessed by the flow-evolved config
 reading G1 0.952 through wave_agree. What failed is the form-only
 search's reach. v10's own named next move (1): a factored
 form-only twin hunt, place-by-place on G1 readings only.
 V: same cut as v10 (places F in [150,3600], B in [30,320],
    g FIXED 1.0 gauge, beta in [0,0.35], gamma in [0,0.7],
    f0 in [60,300]); target = rate_wave10 TARGET (same world).
    FLOW reference = v10 flow-evolved config at full precision
    from rate10_run.log line 74 (provenance: the v10 run's own
    printed config). Anchor: readings(FLOW_REF) must reproduce
    flow 0.952, G1 0.952, G2 0.951 within 0.001 or the run refuses.
 G: selection reads ONLY the final G1 spectrum agreement
    (g1_score: propagate under source_pulse(f0), agree of final
    spectrum against target G1 wave, MAD procedure unchanged).
    No G2 reading, no place-flow reading, no waveform reading
    enters selection at any stage. Search is factored: starts =
    whole-config G1 evolution (seeds 7/21/42, gens 320, pop 48),
    two random configs (seeds 101/202), and the v10 shape-best
    config (form-only produced, rate10_run.log line 101, named
    start). Per start: 3 rounds; per round, per place k=0..4,
    evolve place k (pop 24, gens 60, parents 6) selected on
    g1_score of the full config with other places fixed, then
    deterministic coordinate ascent on place k (scales
    0.04..0.002; f0 moves only at k=0). Global best by g1_score
    kept across starts. Final: whole-config G1 coordinate
    refinement (scales 0.08..0.005). The flow-evolved config and
    the target are never starts and never enter selection.
 theta: same refusals as v10 (mix dominance, |v|>50, non-finite),
    counted in executed; refusal scores -1.
 B2 (thresholds identical to v8/v9/v10 seals): twin G1 wave>=0.9
    AND (FLOW_REF G2 - twin G2 >= 0.10 OR FLOW_REF flow -
    twin flow >= 0.15), gaps computed after the twin is frozen,
    through the v10 readings/flow_agree/wave_agree procedures.
 Plants (must flip or the run reports the plant failure as a
    finding, bars unmoved):
    (p1) witness: g1_score(TARGET) >= 0.999999 (the score can
         read a perfect form match).
    (p2) refusal: g1_score(permuted TARGET [2,0,4,1,3]) < 0.999
         (the score refuses a wrong order; it is not vacuous).
    (p3) twin order: g1_score(permuted twin) <= twin G1 - 0.02
         (the twin's reading is order-sensitive, not a gauge).
    (p4) leakage: g1_score(twin) is bit-identical with the G2
         target wave zeroed (selection cannot see G2).
 Sentinel: FFT-vs-Goertzel corr>=0.99 or refuse; executed
    propagate and flow_reads counts > 0 or refuse.
 Falsifier: factored form-only hunt at this budget still reads
    G1<0.9 -> the search-grain account of the B2 premise failure
    is insufficient and reopens; premise failure reprices to
    form-only landscape hardness at stated budget. If a twin is
    produced and does not break (both gaps under bars), the
    separation claim weakens on this cut: a form-only twin also
    matches G2/flow within bars.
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

def g1_score(cfg):
    """Form-only selection score: final G1 spectrum agreement only.
    Propagates under the pulse isolation alone; reads nothing else."""
    res = rw.propagate(cfg, rw.source_pulse(cfg[0]))
    if res is None:
        return -1.0
    w, _flow = res
    return rw.agree(rw.spec(w), T["G1"]["wave"])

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

def ascent_place_g1(f0, places, k):
    """Deterministic ascent on place k under g1_score (form-only)."""
    p = list(places[k])
    def score(f0v, pv):
        trial = list(places); trial[k] = tuple(pv)
        return g1_score((f0v, trial))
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

def evolve_place_g1(f0, places, k, gens=60, pop=24, seed=7):
    rng = random.Random(seed)
    cands = [(f0, places[k])]
    for _ in range(pop - 1):
        nf0 = f0
        if k == 0:
            nf0 = max(60.0, min(300.0, f0 * math.exp(rng.gauss(0, 0.05))))
        cands.append((nf0, rw.mutate_place(places[k], rng, 0.6)))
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
            cands.append((nf0, rw.mutate_place(pp, rng, 0.6 * (1.0 - gen / gens * 0.6), joint=(k == 0))))
    return best

def factored_hunt(cfg, label, rounds=3):
    f0, places = cfg[0], list(cfg[1])
    cur = g1_score((f0, places))
    print(f"  start {label}: G1={cur:.3f}")
    for rnd in range(rounds):
        for k in range(5):
            b = evolve_place_g1(f0, places, k, seed=1000 * rnd + 100 * k + len(label))
            if b[0] > cur:
                f0 = b[1]; places[k] = b[2]; cur = b[0]
            f0, asc_p, asc_sc = ascent_place_g1(f0, places, k)
            places[k] = asc_p
            if asc_sc > cur:
                cur = asc_sc
            print(f"    {label} r{rnd} place {k}: G1={cur:.3f} f0={f0:.1f} place={tuple(round(x,2) for x in places[k])}")
    return (f0, places), cur

def refine_whole_g1(cfg):
    f0, places = cfg[0], [list(p) for p in cfg[1]]
    best = g1_score((f0, [tuple(p) for p in places]))
    print(f"  whole-refine start G1={best:.3f}")
    for scale in (0.08, 0.04, 0.02, 0.01, 0.005):
        improved = True
        while improved:
            improved = False
            for sgn in (1, -1):
                nf0 = max(60.0, min(300.0, f0 * math.exp(sgn * scale)))
                sc = g1_score((nf0, [tuple(p) for p in places]))
                if sc > best + 1e-4:
                    f0, best, improved = nf0, sc, True
            for k in range(5):
                for j, (lo, hi, logstep) in enumerate(((150.0, 3600.0, True), (30.0, 320.0, True),
                                                       (1.0, 1.0, False), (0.0, 0.35, False),
                                                       (0.0, 0.7, False))):
                    if j == 2:
                        continue
                    for sgn in (1, -1):
                        old = places[k][j]
                        nv = max(lo, min(hi, old * math.exp(sgn * scale))) if logstep else max(lo, min(hi, old + sgn * scale * (0.35 if j == 3 else 0.7)))
                        if nv == old:
                            continue
                        places[k][j] = nv
                        sc = g1_score((f0, [tuple(p) for p in places]))
                        if sc > best + 1e-4:
                            best, improved = sc, True
                        else:
                            places[k][j] = old
        print(f"  whole-refine scale={scale}: G1={best:.3f} f0={f0:.1f}")
    return (f0, [tuple(p) for p in places]), best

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

    print("=== factored form-only twin hunt (selection: final G1 spectrum only) ===")
    starts = []
    for seed in (7, 21, 42):
        b = evolve_whole_g1(seed=seed)
        print(f"whole-G1 evolution seed {seed}: G1={b[0]:.3f}")
        starts.append((f"evol{seed}", b[1]))
    for seed in (101, 202):
        starts.append((f"rand{seed}", rw.random_cfg(random.Random(seed))))
    starts.append(("v10shape", V10_SHAPE_BEST))

    global_best = None
    for label, cfg0 in starts:
        cfg_h, sc_h = factored_hunt(cfg0, label)
        print(f"  start {label} hunted: G1={sc_h:.3f}")
        if global_best is None or sc_h > global_best[0]:
            global_best = (sc_h, cfg_h)

    twin, twin_g1 = refine_whole_g1(global_best[1])
    print(f"TWIN frozen: G1={twin_g1:.3f} f0={twin[0]:.1f} places={[(round(F), round(B), round(g,2), round(b,2), round(gm,2)) for F,B,g,b,gm in twin[1]]}")
    print(f"TWIN full precision: f0={twin[0]!r} places={twin[1]!r}")

    rd = rw.readings(twin)
    t_flow, t_g1, t_g2 = rw.flow_agree(rd), rw.wave_agree(rd, "G1"), rw.wave_agree(rd, "G2")
    print(f"TWIN readings (post-freeze procedures): flow={t_flow:.3f} G1wave={t_g1:.3f} G2wave={t_g2:.3f}")
    print(f"gaps vs FLOW_REF: G2 gap={ref_g2 - t_g2:.3f} (bar >=0.10), flow gap={ref_flow - t_flow:.3f} (bar >=0.15)")

    print("per-place readings (G1/G2 place scores, v10 procedure):")
    for k in range(5):
        s1, s2 = rw.place_scores(twin, k)
        r1, r2 = rw.place_scores(FLOW_REF, k)
        print(f"  place {k}: twin G1={s1:.3f} G2={s2:.3f} | flowref G1={r1:.3f} G2={r2:.3f} | twin place={tuple(round(x,2) for x in twin[1][k])} target={TARGET[1][k]}")

    f0t, placest = TARGET
    perm_t = (f0t, [placest[2], placest[0], placest[4], placest[1], placest[3]])
    perm_twin = (twin[0], [twin[1][2], twin[1][0], twin[1][4], twin[1][1], twin[1][3]])
    p1 = g1_score(TARGET)
    p2 = g1_score(perm_t)
    p3 = g1_score(perm_twin)
    g2wave_save = T["G2"]["wave"].copy()
    T["G2"]["wave"] = T["G2"]["wave"] * 0.0
    p4 = g1_score(twin)
    T["G2"]["wave"] = g2wave_save
    print(f"plant (p1) witness g1_score(TARGET)={p1:.6f} (need >=0.999999)")
    print(f"plant (p2) refusal g1_score(permuted TARGET)={p2:.4f} (need <0.999)")
    print(f"plant (p3) twin order g1_score(permuted twin)={p3:.4f} (need <= twin G1 - 0.02 = {twin_g1 - 0.02:.4f})")
    print(f"plant (p4) leakage g1_score(twin) with G2 zeroed={p4:.6f} vs twin G1={twin_g1:.6f} (need bit-identical)")
    plants_pass = p1 >= 0.999999 and p2 < 0.999 and p3 <= twin_g1 - 0.02 and p4 == twin_g1

    b2 = twin_g1 >= 0.9 and (ref_g2 - t_g2 >= 0.10 or ref_flow - t_flow >= 0.15)
    print(f"B2 shape twin breaks: {'PASS' if b2 else 'FAIL'} (twin G1 {twin_g1:.3f}, G2 gap {ref_g2 - t_g2:.3f}, flow gap {ref_flow - t_flow:.3f})")
    print(f"PLANTS (p1-p4): {'PASS' if plants_pass else 'FAIL'}")
    assert executed["propagate"] > 0 and executed["flow_reads"] > 0, "executed counts zero -- vacuous run"
    print(f"executed: {executed}")

    (_here / "rate11_twin.json").write_text(json.dumps(
        {"f0": twin[0], "places": [list(p) for p in twin[1]],
         "g1": twin_g1, "g2": t_g2, "flow": t_flow,
         "ref_g1": ref_g1, "ref_g2": ref_g2, "ref_flow": ref_flow,
         "b2": b2, "plants_pass": plants_pass}, indent=2))
    write_wav("rate11_twin_G1.wav", rd["G1"]["wave_sig"])
    write_wav("rate11_twin_G2.wav", rd["G2"]["wave_sig"])
    print("twin config + tracks written")

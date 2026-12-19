"""S5 RATE REVISITED (Differential Sound seal, commit 5ea573a; the S5 bar
is unchanged by seal restatement 1, commit 26908bf, which touches S1 only).

Question, under the Useful Pattern (framework/USEFUL_PATTERN.md): is the
RATE v12 shape-fit twin a reading with different loaded history reaching
similar output? Priced experiment as sealed in SEAL.md S5:

  For the v12 twin config (rate12_twin.json) and the flow reference config
  (FLOW_REF, rate10_run.log line 74 / rate12_twin.json b1_cfg), compute
  per-place COMPENSATION LOAD: sensitivity-priced distance from the flow
  reference in (lnF, lnB, beta, gamma),

      load_k = sum_c |delta_c| * |d(G2 place-k reading)/d(coord_c)|

  with the sensitivity measured by central finite differences through the
  v10 readings procedure (rate_wave10.place_scores, G2 component).
  Bar: Spearman rank correlation between per-place load and per-place G2
  shortfall (flowref G2 - twin G2) > 0.7 across the 5 places. If <= 0.7,
  verdict OPEN and the discriminating experiment is search-path load
  tracking (rerun the hunt logging cumulative parameter-path length per
  place). Falsifier for the loaded-history reading: shortfall concentrated
  where load is lowest.

Declared instrument choices (the seal leaves these to the instrument; each
is priced by a robustness reading below, none moves the bar):
  - Sensitivity base point: the flow reference config (the distance is
    priced at the point it is measured from). Twin-base and midpoint-base
    sensitivities are computed as robustness readings.
  - Sensitivity magnitude: load is a priced distance, so the price is
    |derivative|; signed derivatives are printed alongside.
  - Finite-difference steps: h=0.01 in lnF/lnB, h=0.01 in beta/gamma,
    central differences. An h sweep {0.005, 0.01, 0.02, 0.05} prices the
    step choice.
  - G2 place reading: rate_wave10.place_scores(cfg, k)[1], i.e.
    0.5*agree(v)+0.5*agree(r) on the cumulative flow spectra after place
    k under the seeded-noise isolation, against the v10 TARGET flow.

Robustness variants (reported, not the sealed bar):
  (a) unweighted Euclidean distance in normalized coordinates
      (lnF, lnB, beta/0.35, gamma/0.7); sub-variant (a2) additionally
      range-normalizes the log coordinates (lnF/ln(3600/150),
      lnB/ln(320/30)) using the v9-seal V bounds.
  (b) sealed load plus the global f0 term |ln(f0_twin/f0_ref)| times the
      per-place G2 sensitivity to ln f0.

Mechanism diagnostics (post-bar, EMPIRICAL pricing, not bar verdicts):
  - swap decomposition: shortfall_k = own_recovery_k + inherited_k, where
    own_recovery swaps the reference place k into the twin (twin upstream
    kept) and inherited is the shortfall remaining after that swap;
  - single-coordinate excursions: G2 place-k drop when one coordinate of
    place k moves from reference to twin value, on reference upstream and
    on twin upstream;
  - second derivatives (curvature) of the G2 place reading at the
    reference, to price linear-vs-quadratic excursion cost.

Plants (each must flip or the reading it guards is refused):
  P-zero: load(ref, ref) = 0 at every place and shortfall(ref, ref) = 0.
  P-f0: G2 place readings bit-identical under f0 -> f0*exp(+-0.01)
    (the G2 isolation source does not read f0), guarding variant (b).
  P-neg: Spearman(load, -shortfall) flips the sign of
    Spearman(load, shortfall) exactly (negation reverses every rank), so
    the correlation procedure is not structurally signed. (An earlier
    draft reversed the shortfall list by position, which is not rank
    negation; the plant caught its own flaw and was restated.)
  P-anchor: recomputed per-place G1/G2 readings match the printed
    readings in rate12_run.log (lines 261-265) to 0.0015, and FLOW_REF
    parsed from rate10_run.log equals rate12_twin.json b1_cfg exactly;
    both anchors are read from the shipped log files, record count > 0.
  Two-route Spearman: hand rank enumeration vs scipy.stats.spearmanr
    must agree to 1e-9; exact permutation p by enumerating all 120
    permutations of the shortfall ranks.

Outputs: prints every reading; writes s5_results.json and
shots/s5_load_vs_shortfall.png beside this script (paths resolved from
this file, runnable from any working directory).
"""
import ast
import itertools
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOUNDLAB = HERE.parent
sys.path.insert(0, str(SOUNDLAB))

import rate_wave10 as rw  # v10 readings / place_scores procedures

COORDS = [("lnF", 0, True), ("lnB", 1, True), ("beta", 3, False), ("gamma", 4, False)]
H_LN = 0.01
H_BG = 0.01
BAR_RHO = 0.7


def load_configs():
    twin = json.loads((SOUNDLAB / "rate12_twin.json").read_text())
    twin_cfg = (twin["f0"], [tuple(p) for p in twin["places"]])
    ref_cfg = (twin["b1_cfg"]["f0"], [tuple(p) for p in twin["b1_cfg"]["places"]])
    return twin, twin_cfg, ref_cfg


def g2_place(cfg, k):
    s = rw.place_scores(cfg, k)
    assert s != (-1.0, -1.0), f"theta refusal in place_scores at place {k}"
    return s[1]


def place_scores_all(cfg):
    return [rw.place_scores(cfg, k) for k in range(5)]


def with_coord(cfg, k, j, value):
    places = [list(p) for p in cfg[1]]
    places[k][j] = value
    return (cfg[0], [tuple(p) for p in places])


def deltas(twin_cfg, ref_cfg, k):
    tp, rp = twin_cfg[1][k], ref_cfg[1][k]
    return [math.log(tp[0] / rp[0]), math.log(tp[1] / rp[1]), tp[3] - rp[3], tp[4] - rp[4]]


def sensitivities(cfg, k, h_ln=H_LN, h_bg=H_BG):
    """Central FD of G2 place-k reading wrt (lnF, lnB, beta, gamma) at cfg."""
    out = []
    for _name, j, logstep in COORDS:
        h = h_ln if logstep else h_bg
        base = cfg[1][k][j]
        plus = base * math.exp(h) if logstep else base + h
        minus = base * math.exp(-h) if logstep else base - h
        gp = g2_place(with_coord(cfg, k, j, plus), k)
        gm = g2_place(with_coord(cfg, k, j, minus), k)
        out.append((gp - gm) / (2.0 * h))
    return out


def second_derivatives(cfg, k, h_ln=0.05, h_bg=0.05):
    out = []
    g0 = g2_place(cfg, k)
    for _name, j, logstep in COORDS:
        h = h_ln if logstep else h_bg
        base = cfg[1][k][j]
        plus = base * math.exp(h) if logstep else base + h
        minus = base * math.exp(-h) if logstep else base - h
        gp = g2_place(with_coord(cfg, k, j, plus), k)
        gm = g2_place(with_coord(cfg, k, j, minus), k)
        out.append((gp - 2.0 * g0 + gm) / (h * h))
    return out


def load_from_sens(sens, d):
    return sum(abs(di) * abs(si) for di, si in zip(d, sens))


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for t in range(i, j + 1):
            r[order[t]] = avg
        i = j + 1
    return r


def spearman(xs, ys):
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den


def spearman_exact_p(xs, ys):
    """Two-sided exact permutation p: fraction of permutations of ys with
    |rho| >= |rho_observed| (all 120 permutations, n=5)."""
    obs = abs(spearman(xs, ys))
    count = 0
    total = 0
    for perm in itertools.permutations(ys):
        total += 1
        if abs(spearman(xs, list(perm))) >= obs - 1e-12:
            count += 1
    return count / total, count, total


def swap_place(cfg, k, place):
    places = list(cfg[1])
    places[k] = place
    return (cfg[0], places)


def main():
    twin_json, twin_cfg, ref_cfg = load_configs()
    print("=== S5 RATE REVISITED ===")
    print(f"twin f0={twin_cfg[0]!r}  ref f0={ref_cfg[0]!r}  dlnf0={math.log(twin_cfg[0]/ref_cfg[0]):.3e}")

    # ---- P-anchor: FLOW_REF from rate10_run.log vs rate12_twin.json ----
    log10 = (SOUNDLAB / "rate10_run.log").read_text().splitlines()
    flow_lines = [ln for ln in log10 if ln.startswith("FLOW full precision:")]
    assert len(flow_lines) == 1, f"P-anchor: expected 1 FLOW full precision line, got {len(flow_lines)}"
    m = re.match(r"FLOW full precision: f0=(\S+) places=(\[.*\])", flow_lines[0])
    log_f0 = float(m.group(1))
    log_places = [tuple(p) for p in ast.literal_eval(m.group(2))]
    anchor_ref_ok = (log_f0 == ref_cfg[0]) and (log_places == list(ref_cfg[1]))
    print(f"P-anchor FLOW_REF: rate10_run.log records parsed=1, equals b1_cfg exactly: {anchor_ref_ok}")
    assert anchor_ref_ok, "P-anchor failed: FLOW_REF log/json mismatch"

    # ---- per-place readings, anchored to rate12_run.log ----
    twin_scores = place_scores_all(twin_cfg)
    ref_scores = place_scores_all(ref_cfg)
    log12 = (SOUNDLAB / "rate12_run.log").read_text().splitlines()
    printed = {}
    for ln in log12:
        mm = re.match(r"\s*place (\d): twin G1=([\d.]+) G2=([\d.]+) \| flowref G1=([\d.]+) G2=([\d.]+)", ln)
        if mm:
            printed[int(mm.group(1))] = tuple(float(mm.group(i)) for i in (2, 3, 4, 5))
    assert len(printed) == 5, f"P-anchor: expected 5 printed place lines, got {len(printed)}"
    max_anchor_diff = 0.0
    print("\nper-place readings (recomputed via rate_wave10.place_scores):")
    print(" k   twin G1  twin G2   ref G1   ref G2   G2 shortfall(ref-twin)")
    shorts = []
    for k in range(5):
        tg1, tg2 = twin_scores[k]
        rg1, rg2 = ref_scores[k]
        shorts.append(rg2 - tg2)
        p = printed[k]
        max_anchor_diff = max(max_anchor_diff, abs(tg1 - p[0]), abs(tg2 - p[1]),
                              abs(rg1 - p[2]), abs(rg2 - p[3]))
        print(f" {k}   {tg1:.4f}   {tg2:.4f}   {rg1:.4f}   {rg2:.4f}   {rg2-tg2:+.4f}")
    print(f"P-anchor readings: log records parsed=5, max |recomputed-printed| = {max_anchor_diff:.2e} (printed cut is 3 decimals)")
    assert max_anchor_diff <= 0.0015, "P-anchor failed: recomputed readings diverge from rate12_run.log"

    # ---- sealed instrument: sensitivity-priced load at the reference ----
    print("\nsealed instrument: central FD sensitivities of G2 place reading at FLOW_REF")
    print(f" steps: h_ln={H_LN}, h_beta=h_gamma={H_BG}; load = sum |delta|*|sens|")
    sens_ref, loads_sealed, all_deltas = [], [], []
    for k in range(5):
        s = sensitivities(ref_cfg, k)
        d = deltas(twin_cfg, ref_cfg, k)
        sens_ref.append(s)
        all_deltas.append(d)
        loads_sealed.append(load_from_sens(s, d))
        print(f" k={k} deltas(lnF,lnB,beta,gamma)={[round(x,4) for x in d]}")
        print(f"     sens signed={[round(x,4) for x in s]}  load={loads_sealed[-1]:.5f}")
    rho_sealed = spearman(loads_sealed, shorts)
    p_sealed, pc, pt = spearman_exact_p(loads_sealed, shorts)
    print(f" loads sealed = {[round(x,5) for x in loads_sealed]}")
    print(f" shortfalls   = {[round(x,4) for x in shorts]}")
    print(f" Spearman(sealed load, shortfall) = {rho_sealed:.4f}  exact perm p={p_sealed:.4f} ({pc}/{pt})  bar > {BAR_RHO}")

    # two-route Spearman
    from scipy.stats import spearmanr
    rho_scipy = float(spearmanr(loads_sealed, shorts).statistic)
    print(f" two-route check: scipy spearmanr = {rho_scipy:.6f}, |hand-scipy| = {abs(rho_sealed-rho_scipy):.2e}")
    assert abs(rho_sealed - rho_scipy) < 1e-9, "two-route Spearman disagreement"

    # ---- variant (a): Euclidean in normalized coordinates ----
    euclid, euclid_a2 = [], []
    lnf_range = math.log(3600.0 / 150.0)
    lnb_range = math.log(320.0 / 30.0)
    for k in range(5):
        d = all_deltas[k]
        euclid.append(math.sqrt(d[0] ** 2 + d[1] ** 2 + (d[2] / 0.35) ** 2 + (d[3] / 0.7) ** 2))
        euclid_a2.append(math.sqrt((d[0] / lnf_range) ** 2 + (d[1] / lnb_range) ** 2
                                   + (d[2] / 0.35) ** 2 + (d[3] / 0.7) ** 2))
    rho_a = spearman(euclid, shorts)
    rho_a2 = spearman(euclid_a2, shorts)
    print(f"\nvariant (a) Euclidean (lnF, lnB, beta/0.35, gamma/0.7): loads={[round(x,4) for x in euclid]} rho={rho_a:.4f}")
    print(f"variant (a2) range-normalized logs too: loads={[round(x,4) for x in euclid_a2]} rho={rho_a2:.4f}")

    # ---- variant (b): sealed load + global f0 term ----
    dlnf0 = math.log(twin_cfg[0] / ref_cfg[0])
    f0_sens, loads_b, f0_bitdiffs = [], [], []
    for k in range(5):
        gp = g2_place((ref_cfg[0] * math.exp(0.01), ref_cfg[1]), k)
        gm = g2_place((ref_cfg[0] * math.exp(-0.01), ref_cfg[1]), k)
        f0_sens.append((gp - gm) / 0.02)
        f0_bitdiffs.append(gp - gm)
        loads_b.append(loads_sealed[k] + abs(dlnf0) * abs(f0_sens[-1]))
    rho_b = spearman(loads_b, shorts)
    print(f"\nvariant (b) + f0 term: dlnf0={dlnf0:.3e}, per-place G2 sens to lnf0={[round(x,6) for x in f0_sens]}")
    print(f" f0 term per place = {[round(abs(dlnf0)*abs(s),8) for s in f0_sens]}; loads={[round(x,5) for x in loads_b]} rho={rho_b:.4f}")
    print(f" P-f0: max |G2(f0*e^+.01)-G2(f0*e^-.01)| = {max(abs(x) for x in f0_bitdiffs):.3e} (bit-identical: {all(x==0.0 for x in f0_bitdiffs)})")

    # ---- robustness: sensitivity base point + FD step ----
    mid_cfg = ((twin_cfg[0] + ref_cfg[0]) / 2.0,
               [(math.sqrt(twin_cfg[1][k][0] * ref_cfg[1][k][0]),
                 math.sqrt(twin_cfg[1][k][1] * ref_cfg[1][k][1]), 1.0,
                 (twin_cfg[1][k][3] + ref_cfg[1][k][3]) / 2.0,
                 (twin_cfg[1][k][4] + ref_cfg[1][k][4]) / 2.0) for k in range(5)])
    base_rhos = {}
    for name, base in (("twin", twin_cfg), ("midpoint", mid_cfg)):
        loads = [load_from_sens(sensitivities(base, k), all_deltas[k]) for k in range(5)]
        base_rhos[name] = (loads, spearman(loads, shorts))
        print(f"\nrobustness base={name}: loads={[round(x,5) for x in loads]} rho={base_rhos[name][1]:.4f}")
    h_sweep = {}
    for h in (0.005, 0.01, 0.02, 0.05):
        loads = [load_from_sens(sensitivities(ref_cfg, k, h, h), all_deltas[k]) for k in range(5)]
        h_sweep[h] = (loads, spearman(loads, shorts))
        print(f"robustness h={h}: loads={[round(x,5) for x in loads]} rho={h_sweep[h][1]:.4f}")

    # ---- plants ----
    zero_loads = [load_from_sens(sens_ref[k], deltas(ref_cfg, ref_cfg, k)) for k in range(5)]
    zero_shorts = [g2_place(ref_cfg, k) - g2_place(ref_cfg, k) for k in range(5)]
    print(f"\nP-zero: load(ref,ref)={[round(x,6) for x in zero_loads]} shortfall(ref,ref)={zero_shorts}")
    assert all(x == 0.0 for x in zero_loads) and all(x == 0.0 for x in zero_shorts)
    rho_rev = spearman(loads_sealed, [-s for s in shorts])
    print(f"P-neg: Spearman(load, -shortfall) = {rho_rev:.4f} (sign flip vs {rho_sealed:.4f}: {abs(rho_rev + rho_sealed) < 1e-12})")
    assert abs(rho_rev + rho_sealed) < 1e-12, "P-neg failed: correlation procedure did not flip"

    # ---- mechanism diagnostics: swap decomposition ----
    print("\nswap decomposition: shortfall = own_recovery + inherited")
    print(" k  shortfall  hybrid(twinUp+refK) G2  own_recovery  inherited  damage_on_ref(refUp+twinK)")
    decomp = []
    for k in range(5):
        hyb = g2_place(swap_place(twin_cfg, k, ref_cfg[1][k]), k)
        dmg_reading = g2_place(swap_place(ref_cfg, k, twin_cfg[1][k]), k)
        own = hyb - twin_scores[k][1]
        inh = ref_scores[k][1] - hyb
        dmg = ref_scores[k][1] - dmg_reading
        decomp.append({"hybrid_g2": hyb, "own_recovery": own, "inherited": inh,
                       "damage_on_ref": dmg})
        print(f" {k}  {shorts[k]:+.4f}     {hyb:.4f}                  {own:+.4f}       {inh:+.4f}    {dmg:+.4f}")
        assert abs((own + inh) - shorts[k]) < 1e-12, "decomposition does not telescope"

    # ---- mechanism diagnostics: single-coordinate excursions ----
    print("\nsingle-coordinate excursions (G2 place-k drop, coord ref->twin):")
    excursions = []
    for k in range(5):
        rg = ref_scores[k][1]
        drops_ref = []
        for _n, j, _lg in COORDS:
            drops_ref.append(rg - g2_place(with_coord(ref_cfg, k, j, twin_cfg[1][k][j]), k))
        hyb = decomp[k]["hybrid_g2"]
        drops_twin = []
        for _n, j, _lg in COORDS:
            cfg = swap_place(twin_cfg, k, ref_cfg[1][k])
            drops_twin.append(hyb - g2_place(with_coord(cfg, k, j, twin_cfg[1][k][j]), k))
        excursions.append({"ref_upstream": drops_ref, "twin_upstream": drops_twin,
                           "joint_damage_on_ref": decomp[k]["damage_on_ref"],
                           "interaction_ref": decomp[k]["damage_on_ref"] - sum(drops_ref)})
        print(f" k={k} ref-upstream drops(lnF,lnB,beta,gamma)={[round(x,4) for x in drops_ref]} sum={sum(drops_ref):.4f} joint={decomp[k]['damage_on_ref']:.4f} interaction={decomp[k]['damage_on_ref']-sum(drops_ref):+.4f}")
        print(f"     twin-upstream drops={[round(x,4) for x in drops_twin]} sum={sum(drops_twin):.4f} own_recovery={decomp[k]['own_recovery']:.4f}")

    # ---- mechanism diagnostics: curvature at the reference ----
    print("\ncurvature: second derivatives of G2 place reading at FLOW_REF (h=0.05):")
    curv = []
    for k in range(5):
        c = second_derivatives(ref_cfg, k)
        curv.append(c)
        quad = [0.5 * abs(ci) * di * di for ci, di in zip(c, all_deltas[k])]
        lin = [abs(si) * abs(di) for si, di in zip(sens_ref[k], all_deltas[k])]
        print(f" k={k} d2={[round(x,3) for x in c]}")
        print(f"     linear price per coord={[round(x,4) for x in lin]}  quadratic price 0.5|d2|d^2={[round(x,4) for x in quad]}")

    # cumulative excursion damage (diagnostic): running sum of joint damage
    cum_damage = []
    run = 0.0
    for k in range(5):
        run += decomp[k]["damage_on_ref"]
        cum_damage.append(run)
    rho_cum = spearman(cum_damage, shorts)
    print(f"\ncumulative joint excursion damage through place k: {[round(x,4) for x in cum_damage]} rho vs shortfall={rho_cum:.4f}")

    # ---- verdict ----
    verdict = "BAR MET" if rho_sealed > BAR_RHO else "OPEN"
    print(f"\nVERDICT vs sealed bar (Spearman > {BAR_RHO}): rho={rho_sealed:.4f} -> {verdict}")
    if verdict == "OPEN":
        print(" discriminating experiment (seal-named): search-path load tracking --")
        print(" rerun the v12 hunt logging cumulative parameter-path length per place.")
    print(f" executed (rate_wave10 counters): {rw.executed}")
    assert rw.executed["propagate"] > 0 and rw.executed["flow_reads"] >= 0

    results = {
        "cut": {
            "twin_config": "soundlab/rate12_twin.json",
            "flow_ref_config": "rate10_run.log FLOW full precision (== rate12_twin.json b1_cfg)",
            "g2_place_reading": "rate_wave10.place_scores(cfg,k)[1]",
            "fd": {"h_ln": H_LN, "h_beta_gamma": H_BG, "base": "flow reference", "kind": "central"},
            "bar": f"Spearman(sealed load, G2 shortfall) > {BAR_RHO}",
        },
        "places": [
            {
                "k": k,
                "twin_g1": twin_scores[k][0], "twin_g2": twin_scores[k][1],
                "ref_g1": ref_scores[k][0], "ref_g2": ref_scores[k][1],
                "g2_shortfall": shorts[k],
                "deltas": dict(zip([c[0] for c in COORDS], all_deltas[k])),
                "sens_ref_signed": dict(zip([c[0] for c in COORDS], sens_ref[k])),
                "load_sealed": loads_sealed[k],
                "load_euclid_a": euclid[k],
                "load_euclid_a2": euclid_a2[k],
                "load_with_f0_b": loads_b[k],
                "curvature_ref": dict(zip([c[0] for c in COORDS], curv[k])),
                "swap_decomposition": decomp[k],
                "excursions": excursions[k],
            } for k in range(5)
        ],
        "correlations": {
            "sealed_sensitivity_priced": {"rho": rho_sealed, "exact_perm_p_two_sided": p_sealed,
                                          "perm_count": [pc, pt]},
            "a_euclid_normalized": {"rho": rho_a},
            "a2_euclid_range_normalized": {"rho": rho_a2},
            "b_sealed_plus_f0": {"rho": rho_b, "dlnf0": dlnf0,
                                 "f0_sens_per_place": f0_sens},
            "robustness_twin_base": {"rho": base_rhos["twin"][1], "loads": base_rhos["twin"][0]},
            "robustness_midpoint_base": {"rho": base_rhos["midpoint"][1], "loads": base_rhos["midpoint"][0]},
            "robustness_h_sweep": {str(h): {"rho": v[1], "loads": v[0]} for h, v in h_sweep.items()},
            "diagnostic_cumulative_excursion_damage": {"rho": rho_cum, "cumulative": cum_damage},
        },
        "plants": {
            "P-anchor_flow_ref_exact": anchor_ref_ok,
            "P-anchor_readings_max_diff": max_anchor_diff,
            "P-zero_loads": zero_loads,
            "P-f0_bitdiffs": f0_bitdiffs,
            "P-neg_rho": rho_rev,
            "two_route_spearman_scipy": rho_scipy,
        },
        "verdict": verdict,
        "executed": rw.executed,
    }
    out_json = HERE / "s5_results.json"
    out_json.write_text(json.dumps(results, indent=2))
    print(f"wrote {out_json}")

    make_chart(loads_sealed, euclid, shorts, decomp, rho_sealed, rho_a)
    return results


def make_chart(loads_sealed, euclid, shorts, decomp, rho_sealed, rho_a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ks = list(range(5))
    fig, axes = plt.subplots(3, 1, figsize=(8.5, 9.5), sharex=True)
    fig.suptitle("S5 RATE revisited: per-place compensation load vs G2 shortfall\n"
                 "(twin = v12 shape-fit, ref = FLOW_REF; readings via rate_wave10.place_scores)")

    ax = axes[0]
    ax.bar([k - 0.18 for k in ks], loads_sealed, width=0.36, color="#4C72B0",
           label="sealed load: sum |delta|*|dG2/dcoord| at ref")
    ax.set_ylabel("sealed load")
    ax2 = ax.twinx()
    ax2.plot(ks, shorts, "o-", color="#C44E52", label="G2 shortfall (ref - twin)")
    ax2.axhline(0, color="#C44E52", lw=0.6, ls="--")
    ax2.set_ylabel("G2 shortfall", color="#C44E52")
    ax.set_title(f"A. Sealed sensitivity-priced load  (Spearman rho = {rho_sealed:.2f}, bar > 0.7)")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper center", fontsize=8)

    ax = axes[1]
    ax.bar([k - 0.18 for k in ks], euclid, width=0.36, color="#55A868",
           label="variant (a) Euclidean (lnF, lnB, beta/0.35, gamma/0.7)")
    ax.set_ylabel("Euclidean load")
    ax2 = ax.twinx()
    ax2.plot(ks, shorts, "o-", color="#C44E52", label="G2 shortfall (ref - twin)")
    ax2.axhline(0, color="#C44E52", lw=0.6, ls="--")
    ax2.set_ylabel("G2 shortfall", color="#C44E52")
    ax.set_title(f"B. Variant (a) displacement load  (Spearman rho = {rho_a:.2f})")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8)

    ax = axes[2]
    own = [decomp[k]["own_recovery"] for k in ks]
    inh = [decomp[k]["inherited"] for k in ks]
    ax.bar([k - 0.18 for k in ks], own, width=0.36, color="#4C72B0", label="own-place recovery (swap ref place k into twin)")
    ax.bar([k + 0.18 for k in ks], inh, width=0.36, color="#DD8452", label="inherited shortfall remaining after swap")
    ax.plot(ks, shorts, "o-", color="#C44E52", label="G2 shortfall = own + inherited")
    ax.axhline(0, color="k", lw=0.6, ls="--")
    ax.set_ylabel("G2 reading units")
    ax.set_xlabel("place k")
    ax.set_xticks(ks)
    ax.set_title("C. Swap decomposition: where each place's shortfall is carried")
    ax.legend(loc="upper left", fontsize=8)

    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out = HERE / "shots" / "s5_load_vs_shortfall.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=160)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

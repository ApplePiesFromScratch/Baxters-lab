"""S5B discriminating experiments (Differential Sound; seal SEAL_S5B.md,
committed eed4fb3 before this code ran).

Exp 1 (search-path load tracking): rerun the v12 hunt from
rate_wave12.py logging cumulative parameter-path length per place in
normalized coordinates (lnF, lnB, beta/0.35, gamma/0.7) along the
incumbent config's traversed history on the winning lineage. The hunt
functions below are copied verbatim from rate_wave12.py with logging
hooks added at accepted incumbent updates only (evolution replacement
jumps, accepted joint-ascent moves, kept-swap slot jumps plus kept
re-ascent moves); selection still reads g1_score alone, so the rerun
must reproduce the shipped twin (P-anchor-rerun) or the Exp 1 bar is
refused. Bars (SEAL_S5B.md, conjunctive): B-PATH-a Spearman(path,
shortfall) > 0.7 AND B-PATH-b Spearman(path, excursion damage) > 0.7.

Exp 2 (signed excursion-priced cumulative load, successor instrument):
inc_k = own recovery_k (twin place k's G2 cost on twin upstream,
negative = repair), L_k = sum_{j<=k} inc_j, own/inherited
decomposition reported per place. Bars (conjunctive): B-SIGNED-a
Spearman(L, shortfall) > 0.7; B-SIGNED-b inc_4 < 0 and L_4 < L_3
(repayment priced); B-SIGNED-c inc_3 < inherited_3 and L_2 > inc_3
(place-3 separation). Control: ref-upstream cumulative damage C_k.

Overall: loaded-history claim SUPPORTED-on-cut iff B-PATH and
B-SIGNED both pass; any failed conjunct leaves the claim OPEN with
the failing conjunct named.

Plants: P-anchor-rerun (rerun twin == shipped twin exactly;
rate12_anchor procedure within 1e-6; shortfalls vs rate12_run.log
printed lines <= 0.0015 and vs s5_results.json <= 1e-6);
P-anchor-ref (FLOW_REF log == b1_cfg exactly); P-zero (ref vs ref
reads 0; all-zero path refused by Spearman zero-variance rule);
P-path-shuffle (fixed permutation (1,3,0,4,2) flips conjunctive
B-PATH to fail); P-sign (value negation flips rho exactly);
P-repair-clip (zero-clipped increments flip B-SIGNED-b to fail);
two-route Spearman (hand vs scipy < 1e-9; exact permutation p by
120-permutation enumeration cross-checked by rank-difference route).

Outputs: prints every reading; writes s5b_results.json and
shots/s5b_path_vs_shortfall.png beside this script (paths resolved
from this file, runnable from any working directory).
"""
import ast
import itertools
import json
import math
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOUNDLAB = HERE.parent
sys.path.insert(0, str(SOUNDLAB))

import rate_wave12 as r12  # v12 hunt procedures + memoised g1_score
import rate_wave10 as rw   # v10 readings / place_scores procedures

BAR_RHO = 0.7
SHUFFLE_PI = (1, 3, 0, 4, 2)
T0 = time.time()


def stamp(msg):
    print(f"[{time.time() - T0:8.1f}s] {msg}", flush=True)


# ---------------------------------------------------------------- path log
def norm_vec(p):
    return (math.log(p[0]), math.log(p[1]), p[3] / 0.35, p[4] / 0.7)


def norm_dist(pa, pb):
    va, vb = norm_vec(pa), norm_vec(pb)
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(va, vb)))


class PathLog:
    """Cumulative incumbent-trajectory path length per place slot."""

    def __init__(self):
        self.length = [0.0] * 5
        self.by_kind = {k: {"evolve": 0.0, "ascent": 0.0, "swap": 0.0} for k in range(5)}
        self.steps = {k: {"evolve": 0, "ascent": 0, "swap": 0} for k in range(5)}
        self.f0_length = 0.0
        self.f0_steps = 0

    def add_place(self, k, old_p, new_p, kind):
        d = norm_dist(old_p, new_p)
        self.length[k] += d
        self.by_kind[k][kind] += d
        self.steps[k][kind] += 1
        return d

    def add_f0(self, old_f0, new_f0):
        self.f0_length += abs(math.log(new_f0 / old_f0))
        self.f0_steps += 1

    def merge(self, other):
        for k in range(5):
            self.length[k] += other.length[k]
            for kind in self.by_kind[k]:
                self.by_kind[k][kind] += other.by_kind[k][kind]
                self.steps[k][kind] += other.steps[k][kind]
        self.f0_length += other.f0_length
        self.f0_steps += other.f0_steps

    def snapshot(self):
        return {
            "length": list(self.length),
            "by_kind": {str(k): dict(v) for k, v in self.by_kind.items()},
            "steps": {str(k): dict(v) for k, v in self.steps.items()},
            "f0_length": self.f0_length,
            "f0_steps": self.f0_steps,
        }

    @classmethod
    def from_snapshot(cls, snap):
        log = cls()
        log.length = list(snap["length"])
        log.by_kind = {int(k): dict(v) for k, v in snap["by_kind"].items()}
        log.steps = {int(k): dict(v) for k, v in snap["steps"].items()}
        log.f0_length = snap["f0_length"]
        log.f0_steps = snap["f0_steps"]
        return log


CKPT = HERE / "s5b_checkpoint.json"


def load_ckpt():
    if CKPT.exists():
        return json.loads(CKPT.read_text())
    return {}


def save_ckpt(ckpt):
    CKPT.write_text(json.dumps(ckpt))


def cfg_to_json(cfg):
    return {"f0": cfg[0], "places": [list(p) for p in cfg[1]]}


def cfg_from_json(d):
    return (d["f0"], [tuple(p) for p in d["places"]])


# ------------------------------------------- v12 hunt, verbatim + log hooks
def joint_ascent_place(f0, places, k, scales=(0.16, 0.08, 0.04, 0.02, 0.01, 0.005, 0.002), log=None):
    """rate_wave12.joint_ascent_place verbatim; accepted moves logged."""
    p = list(places[k])
    def score(f0v, pv):
        trial = list(places); trial[k] = tuple(pv)
        return r12.g1_score((f0v, trial))
    cur = score(f0, p)
    for scale in scales:
        improved = True
        while improved:
            improved = False
            # joint (B, beta, gamma) directions
            for d in r12.DIRS26:
                cand = list(p)
                cand[1] = max(30.0, min(320.0, p[1] * math.exp(d[0] * scale)))
                cand[3] = max(0.0, min(0.35, p[3] + d[1] * scale * 0.35))
                cand[4] = max(0.0, min(0.7, p[4] + d[2] * scale * 0.7))
                if cand == p:
                    continue
                sc = score(f0, cand)
                if sc > cur + 1e-4:
                    if log is not None:
                        log.add_place(k, p, cand, "ascent")
                    p, cur, improved = cand, sc, True
            # F coordinate
            for sgn in (1, -1):
                cand = list(p)
                cand[0] = max(150.0, min(3600.0, p[0] * math.exp(sgn * scale)))
                if cand[0] == p[0]:
                    continue
                sc = score(f0, cand)
                if sc > cur + 1e-4:
                    if log is not None:
                        log.add_place(k, p, cand, "ascent")
                    p, cur, improved = cand, sc, True
            # f0 coordinate at k=0
            if k == 0:
                for sgn in (1, -1):
                    nf0 = max(60.0, min(300.0, f0 * math.exp(sgn * scale)))
                    if nf0 == f0:
                        continue
                    sc = score(nf0, p)
                    if sc > cur + 1e-4:
                        if log is not None:
                            log.add_f0(f0, nf0)
                        f0, cur, improved = nf0, sc, True
    return f0, tuple(p), cur


def swap_phase(f0, places, label="", max_rounds=3, log=None):
    """rate_wave12.swap_phase verbatim; kept swap's slot jumps and
    re-ascent moves logged (discarded trials are not incumbent steps)."""
    places = list(places)
    cur = r12.g1_score((f0, places))
    for rnd in range(max_rounds):
        best = None
        for i in range(5):
            for j in range(i + 1, 5):
                trial = list(places)
                trial[i], trial[j] = trial[j], trial[i]
                tlog = PathLog()
                tlog.add_place(i, places[i], places[j], "swap")
                tlog.add_place(j, places[j], places[i], "swap")
                tf0 = f0
                for k in (i, j):
                    tf0, tp, _ = joint_ascent_place(tf0, trial, k,
                                                    scales=(0.08, 0.04, 0.02, 0.01, 0.005),
                                                    log=tlog)
                    trial[k] = tp
                sc = r12.g1_score((tf0, trial))
                if best is None or sc > best[0]:
                    best = (sc, tf0, trial, (i, j), tlog)
        if best is not None and best[0] > cur + 1e-4:
            cur, f0, places = best[0], best[1], best[2]
            if log is not None:
                log.merge(best[4])
            print(f"    {label} swap r{rnd}: swap {best[3]} kept, G1={cur:.4f}", flush=True)
        else:
            print(f"    {label} swap r{rnd}: no improving swap (best {best[0]:.4f} <= {cur:.4f})", flush=True)
            break
    return f0, places, cur


def evolve_place_g1(f0, places, k, gens=60, pop=24, seed=7):
    """rate_wave12.evolve_place_g1 verbatim (no incumbent steps inside;
    the elite jump is logged by hunt_v12 on acceptance)."""
    import random
    rng = random.Random(seed)
    cands = [(f0, places[k])]
    for _ in range(pop - 1):
        nf0 = f0
        if k == 0:
            nf0 = max(60.0, min(300.0, f0 * math.exp(rng.gauss(0, 0.05))))
        cands.append((nf0, r12.mutate_place_v12(places[k], rng, 0.6)))
    best = None
    for gen in range(gens):
        scored = []
        for (cf0, cp) in cands:
            trial = list(places); trial[k] = cp
            scored.append((r12.g1_score((cf0, trial)), cf0, cp))
        scored.sort(key=lambda s: -s[0])
        best = scored[0]
        parents = scored[:6]
        cands = [(p[1], p[2]) for p in parents]
        for _ in range(pop - 6):
            pf0, pp = rng.choice(parents)[1], rng.choice(parents)[2]
            nf0 = pf0
            if k == 0:
                nf0 = max(60.0, min(300.0, pf0 * math.exp(rng.gauss(0, 0.03))))
            cands.append((nf0, r12.mutate_place_v12(pp, rng, 0.6 * (1.0 - gen / gens * 0.6))))
    return best


def hunt_v12(cfg, label, rounds=3, log=None):
    """rate_wave12.hunt_v12 verbatim; accepted elite jumps logged."""
    f0, places = cfg[0], list(cfg[1])
    cur = r12.g1_score((f0, places))
    print(f"  start {label}: G1={cur:.4f}", flush=True)
    for rnd in range(rounds):
        for k in range(5):
            b = evolve_place_g1(f0, places, k, seed=1000 * rnd + 100 * k + len(label))
            if b[0] > cur:
                if log is not None:
                    log.add_place(k, places[k], b[2], "evolve")
                    if b[1] != f0:
                        log.add_f0(f0, b[1])
                f0 = b[1]; places[k] = b[2]; cur = b[0]
            f0, asc_p, asc_sc = joint_ascent_place(f0, places, k, log=log)
            places[k] = asc_p
            if asc_sc > cur:
                cur = asc_sc
            print(f"    {label} r{rnd} place {k}: G1={cur:.4f} f0={f0:.1f} place={tuple(round(x,2) for x in places[k])}", flush=True)
        f0, places, cur = swap_phase(f0, places, label=f"{label} r{rnd}", log=log)
    return (f0, places), cur


def refine_v12(cfg, log=None):
    """rate_wave12.refine_v12 verbatim; incumbent steps logged."""
    f0, places = cfg[0], list(cfg[1])
    cur = r12.g1_score((f0, places))
    print(f"  refine start G1={cur:.4f}", flush=True)
    for it in range(4):
        prev = cur
        for k in range(5):
            f0, asc_p, asc_sc = joint_ascent_place(f0, places, k, log=log)
            places[k] = asc_p
            if asc_sc > cur:
                cur = asc_sc
        f0, places, cur = swap_phase(f0, places, label=f"refine it{it}", log=log)
        print(f"  refine it{it}: G1={cur:.4f} f0={f0:.1f}", flush=True)
        if cur - prev <= 1e-4:
            break
    return (f0, places), cur


# ---------------------------------------------------------------- statistics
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
    """Spearman rho; zero-variance input refused (declared theta)."""
    if len(set(xs)) == 1 or len(set(ys)) == 1:
        raise ValueError("spearman refused: zero-variance input")
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den


def spearman_exact_p(xs, ys):
    """Exact two-sided permutation p, two routes with equal counts.

    Route 1: permute ys values, hand spearman each time.
    Route 2: permute rank indices; rank-difference formula when both
    inputs untied, Pearson-on-ranks otherwise."""
    obs = abs(spearman(xs, ys))
    count1 = 0
    total = 0
    for perm in itertools.permutations(ys):
        total += 1
        if abs(spearman(xs, list(perm))) >= obs - 1e-12:
            count1 += 1
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    untied = len(set(rx)) == n and len(set(ry)) == n
    count2 = 0
    for idx in itertools.permutations(range(n)):
        pry = [ry[i] for i in idx]
        if untied:
            d2 = sum((a - b) ** 2 for a, b in zip(rx, pry))
            rho = 1.0 - 6.0 * d2 / (n * (n * n - 1))
        else:
            mx, my = sum(rx) / n, sum(pry) / n
            num = sum((a - mx) * (b - my) for a, b in zip(rx, pry))
            den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in pry))
            rho = num / den
        if abs(rho) >= obs - 1e-12:
            count2 += 1
    assert count1 == count2, f"two-route permutation count disagreement: {count1} vs {count2}"
    return count1 / total, count1, total


def rho_report(xs, ys, label):
    rho = spearman(xs, ys)
    p, pc, pt = spearman_exact_p(xs, ys)
    from scipy.stats import spearmanr
    rho_scipy = float(spearmanr(xs, ys).statistic)
    assert abs(rho - rho_scipy) < 1e-9, f"two-route Spearman disagreement on {label}"
    print(f" {label}: rho={rho:+.4f} exact p={p:.4f} ({pc}/{pt}) scipy={rho_scipy:+.6f}")
    return {"rho": rho, "exact_perm_p_two_sided": p, "perm_count": [pc, pt],
            "scipy_rho": rho_scipy}


# ---------------------------------------------------------------- readings
def g2_place(cfg, k):
    s = rw.place_scores(cfg, k)
    assert s != (-1.0, -1.0), f"theta refusal in place_scores at place {k}"
    return s[1]


def swap_place(cfg, k, place):
    places = list(cfg[1])
    places[k] = place
    return (cfg[0], places)


def main():
    stamp("=== S5B: path tracking + signed excursion load ===")
    twin_json = json.loads((SOUNDLAB / "rate12_twin.json").read_text())
    shipped_twin = (twin_json["f0"], [tuple(p) for p in twin_json["places"]])
    ref_cfg = (twin_json["b1_cfg"]["f0"], [tuple(p) for p in twin_json["b1_cfg"]["places"]])

    # ---- P-anchor-ref ----
    log10 = (SOUNDLAB / "rate10_run.log").read_text().splitlines()
    flow_lines = [ln for ln in log10 if ln.startswith("FLOW full precision:")]
    assert len(flow_lines) == 1, f"P-anchor-ref: expected 1 FLOW line, got {len(flow_lines)}"
    m = re.match(r"FLOW full precision: f0=(\S+) places=(\[.*\])", flow_lines[0])
    log_ref = (float(m.group(1)), [tuple(p) for p in ast.literal_eval(m.group(2))])
    anchor_ref_ok = (log_ref[0] == ref_cfg[0]) and (log_ref[1] == list(ref_cfg[1]))
    print(f"P-anchor-ref: rate10_run.log records parsed=1, equals b1_cfg exactly: {anchor_ref_ok}")
    assert anchor_ref_ok

    # ---- Exp 2 readings on shipped twin (anchored independently) ----
    stamp("Exp 2 readings through place_scores (shipped twin vs FLOW_REF)")
    twin_scores = [rw.place_scores(shipped_twin, k) for k in range(5)]
    ref_scores = [rw.place_scores(ref_cfg, k) for k in range(5)]
    for k in range(5):
        assert twin_scores[k] != (-1.0, -1.0) and ref_scores[k] != (-1.0, -1.0)
    shorts = [ref_scores[k][1] - twin_scores[k][1] for k in range(5)]

    log12 = (SOUNDLAB / "rate12_run.log").read_text().splitlines()
    printed = {}
    for ln in log12:
        mm = re.match(r"\s*place (\d): twin G1=([\d.]+) G2=([\d.]+) \| flowref G1=([\d.]+) G2=([\d.]+)", ln)
        if mm:
            printed[int(mm.group(1))] = tuple(float(mm.group(i)) for i in (2, 3, 4, 5))
    assert len(printed) == 5
    max_anchor_diff = 0.0
    for k in range(5):
        p = printed[k]
        max_anchor_diff = max(max_anchor_diff, abs(twin_scores[k][0] - p[0]),
                              abs(twin_scores[k][1] - p[1]), abs(ref_scores[k][0] - p[2]),
                              abs(ref_scores[k][1] - p[3]))
    s5 = json.loads((HERE / "s5_results.json").read_text())
    s5_shorts = [s5["places"][k]["g2_shortfall"] for k in range(5)]
    max_s5_diff = max(abs(a - b) for a, b in zip(shorts, s5_shorts))
    print(f"anchor readings: max |recomputed-printed|={max_anchor_diff:.2e} (bar <=0.0015); "
          f"max |shortfall - s5_results.json|={max_s5_diff:.2e} (bar <=1e-6)")
    anchor_readings_ok = max_anchor_diff <= 0.0015 and max_s5_diff <= 1e-6

    print(" k   twin G2   ref G2   shortfall   damage(ref-up)  own_recovery  inherited   inc   L(cum signed)   C(cum ref-up)")
    decomp = []
    L, C = [], []
    run_L = run_C = 0.0
    for k in range(5):
        hyb = g2_place(swap_place(shipped_twin, k, ref_cfg[1][k]), k)
        dmg_reading = g2_place(swap_place(ref_cfg, k, shipped_twin[1][k]), k)
        own = hyb - twin_scores[k][1]
        inh = ref_scores[k][1] - hyb
        dmg = ref_scores[k][1] - dmg_reading
        assert abs((own + inh) - shorts[k]) < 1e-12, "decomposition does not telescope"
        run_L += own
        run_C += dmg
        L.append(run_L)
        C.append(run_C)
        decomp.append({"hybrid_g2": hyb, "own_recovery": own, "inherited": inh,
                       "damage_on_ref": dmg, "inc_signed": own,
                       "L_cum_signed": run_L, "C_cum_ref_upstream": run_C})
        print(f" {k}   {twin_scores[k][1]:.4f}    {ref_scores[k][1]:.4f}   {shorts[k]:+.4f}      {dmg:+.4f}         {own:+.4f}      {inh:+.4f}   {own:+.4f}   {run_L:+.4f}        {run_C:+.4f}")
    damages = [d["damage_on_ref"] for d in decomp]
    owns = [d["own_recovery"] for d in decomp]
    inhs = [d["inherited"] for d in decomp]

    print("\nExp 2 correlations:")
    corr_L = rho_report(L, shorts, "Spearman(L signed cum, shortfall)")
    corr_C = rho_report(C, shorts, "Spearman(C ref-up cum, shortfall) [control]")
    corr_dmg = rho_report(damages, shorts, "Spearman(damage, shortfall) [reading]")

    b_signed_a = corr_L["rho"] > BAR_RHO
    b_signed_b = (owns[4] < 0.0) and (L[4] < L[3])
    b_signed_c = (owns[3] < inhs[3]) and (L[2] > owns[3])
    b_signed = b_signed_a and b_signed_b and b_signed_c
    print(f"B-SIGNED-a rho(L,shortfall)={corr_L['rho']:+.4f} > {BAR_RHO}: {b_signed_a}")
    print(f"B-SIGNED-b inc_4={owns[4]:+.4f} < 0 and L_4={L[4]:+.4f} < L_3={L[3]:+.4f}: {b_signed_b} "
          f"(load drop {L[3]-L[4]:.4f}; shortfall drop {shorts[3]-shorts[4]:.4f})")
    print(f"B-SIGNED-c inc_3={owns[3]:+.4f} < inherited_3={inhs[3]:+.4f} and L_2={L[2]:+.4f} > inc_3: {b_signed_c}")
    print(f"B-SIGNED conjunctive: {'PASS' if b_signed else 'FAIL'}")
    print(f"control C: C_4={C[4]:+.4f} vs C_3={C[3]:+.4f} (repayment shape for C: {C[4] < C[3]}); rho(C,shortfall)={corr_C['rho']:+.4f}")

    # ---- Exp 2 plants ----
    zero_shorts = [g2_place(ref_cfg, k) - g2_place(ref_cfg, k) for k in range(5)]
    zero_dmg = [ref_scores[k][1] - g2_place(swap_place(ref_cfg, k, ref_cfg[1][k]), k) for k in range(5)]
    zero_own = [g2_place(swap_place(ref_cfg, k, ref_cfg[1][k]), k) - ref_scores[k][1] for k in range(5)]
    zero_L = []
    run = 0.0
    for k in range(5):
        run += zero_own[k]
        zero_L.append(run)
    p_zero_exp2 = all(x == 0.0 for x in zero_shorts + zero_dmg + zero_own + zero_L)
    print(f"\nP-zero (Exp2): ref-vs-ref shortfall/damage/own/L all zero: {p_zero_exp2}")
    rho_neg_L = spearman(L, [-s for s in shorts])
    p_sign_L = abs(rho_neg_L + corr_L["rho"]) < 1e-12
    print(f"P-sign (L): Spearman(L,-shortfall)={rho_neg_L:+.4f} exact flip: {p_sign_L}")
    clipped = []
    run = 0.0
    for k in range(5):
        run += max(owns[k], 0.0)
        clipped.append(run)
    clip_b = (max(owns[4], 0.0) < 0.0) and (clipped[4] < clipped[3])
    rho_clip = spearman(clipped, shorts)
    p_repair_clip = not clip_b
    print(f"P-repair-clip: clipped L'={[round(x,4) for x in clipped]}; B-SIGNED-b under clip: {clip_b} "
          f"(plant flips to fail: {p_repair_clip}); rho(L',shortfall)={rho_clip:+.4f}")

    # ---- Exp 1: rerun the v12 hunt with path logging ----
    stamp("Exp 1: v12 hunt rerun with path logging")
    gc = rw.goertzel_check()
    print(f"sentinel FFT-vs-Goertzel corr={gc:.4f} (need >=0.99)")
    assert gc >= 0.99
    rd_ref = rw.readings(r12.FLOW_REF)
    ref_flow, ref_g1, ref_g2 = rw.flow_agree(rd_ref), rw.wave_agree(rd_ref, "G1"), rw.wave_agree(rd_ref, "G2")
    print(f"anchor FLOW_REF re-read: flow={ref_flow:.3f} G1={ref_g1:.3f} G2={ref_g2:.3f} (need 0.952/0.952/0.951 +-0.001)")
    assert abs(ref_flow - 0.952) <= 0.001 and abs(ref_g1 - 0.952) <= 0.001 and abs(ref_g2 - 0.951) <= 0.001

    ckpt = load_ckpt()
    if ckpt:
        stamp(f"checkpoint loaded: starts={sorted(ckpt.get('starts', {}))} "
              f"hunts={sorted(ckpt.get('hunts', {}))} refine={'refine' in ckpt}")
    ckpt.setdefault("starts", {})
    ckpt.setdefault("hunts", {})

    starts = [("v11twin", r12.V11_TWIN), ("v10shape", r12.V10_SHAPE_BEST)]
    for seed in (7, 21, 42):
        lbl = f"evol{seed}"
        if lbl in ckpt["starts"]:
            starts.append((lbl, cfg_from_json(ckpt["starts"][lbl]["cfg"])))
            print(f"whole-G1 evolution seed {seed}: G1={ckpt['starts'][lbl]['score']:.4f} (checkpoint)", flush=True)
        else:
            b = r12.evolve_whole_g1(seed=seed)
            print(f"whole-G1 evolution seed {seed}: G1={b[0]:.4f}", flush=True)
            ckpt["starts"][lbl] = {"score": b[0], "cfg": cfg_to_json(b[1])}
            save_ckpt(ckpt)
            starts.append((lbl, b[1]))
    import random
    for seed in (101, 202):
        starts.append((f"rand{seed}", rw.random_cfg(random.Random(seed))))

    hunt_results = {}
    global_best = None
    for label, cfg0 in starts:
        if label in ckpt["hunts"]:
            h = ckpt["hunts"][label]
            cfg_h, sc_h = cfg_from_json(h["cfg"]), h["score"]
            log = PathLog.from_snapshot(h["log"])
            stamp(f"start {label} hunted: G1={sc_h:.4f} path={[round(x,3) for x in log.length]} (checkpoint)")
        else:
            log = PathLog()
            cfg_h, sc_h = hunt_v12(cfg0, label, log=log)
            stamp(f"start {label} hunted: G1={sc_h:.4f} path={[round(x,3) for x in log.length]}")
            ckpt["hunts"][label] = {"score": sc_h, "cfg": cfg_to_json(cfg_h),
                                    "log": log.snapshot()}
            save_ckpt(ckpt)
        hunt_results[label] = {"score": sc_h, "cfg": cfg_h, "log": log}
        if global_best is None or sc_h > global_best[0]:
            global_best = (sc_h, cfg_h, label, log)

    win_label = global_best[2]
    win_log = global_best[3]
    hunt_path = list(win_log.length)
    stamp(f"global best start: {win_label} G1={global_best[0]:.4f}; refining")
    if "refine" in ckpt:
        rerun_twin = cfg_from_json(ckpt["refine"]["cfg"])
        rerun_g1 = ckpt["refine"]["score"]
        win_log = PathLog.from_snapshot(ckpt["refine"]["log"])
        stamp("refine loaded from checkpoint")
    else:
        rerun_twin, rerun_g1 = refine_v12(global_best[1], log=win_log)
        ckpt["refine"] = {"score": rerun_g1, "cfg": cfg_to_json(rerun_twin),
                          "log": win_log.snapshot()}
        save_ckpt(ckpt)
    path = list(win_log.length)
    refine_path = [path[k] - hunt_path[k] for k in range(5)]
    stamp(f"rerun TWIN frozen: G1={rerun_g1:.6f} path={[round(x,4) for x in path]}")

    # ---- P-anchor-rerun ----
    exact_match = (rerun_twin[0] == shipped_twin[0]) and \
        (list(rerun_twin[1]) == list(shipped_twin[1]))
    rd_rt = rw.readings(rerun_twin)
    rt_g1, rt_g2, rt_fl = rw.wave_agree(rd_rt, "G1"), rw.wave_agree(rd_rt, "G2"), rw.flow_agree(rd_rt)
    anchor_proc_ok = abs(rt_g1 - twin_json["g1"]) < 1e-6 and abs(rt_g2 - twin_json["g2"]) < 1e-6 \
        and abs(rt_fl - twin_json["flow"]) < 1e-6
    max_coord_diff = 0.0
    for k in range(5):
        for j in range(5):
            max_coord_diff = max(max_coord_diff, abs(rerun_twin[1][k][j] - shipped_twin[1][k][j]))
    p_anchor_rerun = exact_match and anchor_proc_ok and anchor_readings_ok
    print(f"P-anchor-rerun: exact config match={exact_match}; rate12_anchor procedure "
          f"G1={rt_g1:.6f} G2={rt_g2:.6f} flow={rt_fl:.6f} within 1e-6 of recorded: {anchor_proc_ok}; "
          f"max coord diff={max_coord_diff:.3e}; anchor readings ok: {anchor_readings_ok}; "
          f"plant: {p_anchor_rerun}")

    # ---- Exp 1 bars ----
    print("\nExp 1 path readings (winning lineage):")
    print(f" winner start={win_label}; hunt path={[round(x,4) for x in hunt_path]}; "
          f"refine path={[round(x,4) for x in refine_path]}; total path={[round(x,4) for x in path]}")
    print(f" f0 path length={win_log.f0_length:.4f} over {win_log.f0_steps} accepted f0 moves (reported, not in path_k)")
    for k in range(5):
        print(f"  place {k}: path={path[k]:.4f} by_kind={ {kk: round(vv,4) for kk,vv in win_log.by_kind[k].items()} } "
              f"steps={win_log.steps[k]}")
    corr_path_short = rho_report(path, shorts, "Spearman(path, shortfall)")
    corr_path_dmg = rho_report(path, damages, "Spearman(path, excursion damage)")
    corr_path_own = rho_report(path, owns, "Spearman(path, own recovery) [separation reading]")
    corr_path_inh = rho_report(path, inhs, "Spearman(path, inherited) [separation reading]")
    path_ranks = ranks(path)
    own_ranks = ranks(owns)
    inh_ranks = ranks(inhs)
    short_ranks = ranks(shorts)
    print(f" place-3 separation: path rank={path_ranks[3]:.0f}, own rank={own_ranks[3]:.0f}, "
          f"inherited rank={inh_ranks[3]:.0f}, shortfall rank={short_ranks[3]:.0f} (of 5)")

    b_path_a = corr_path_short["rho"] > BAR_RHO
    b_path_b = corr_path_dmg["rho"] > BAR_RHO
    b_path = b_path_a and b_path_b
    print(f"B-PATH-a rho(path,shortfall)={corr_path_short['rho']:+.4f} > {BAR_RHO}: {b_path_a}")
    print(f"B-PATH-b rho(path,damage)={corr_path_dmg['rho']:+.4f} > {BAR_RHO}: {b_path_b}")
    print(f"B-PATH conjunctive (min rho={min(corr_path_short['rho'], corr_path_dmg['rho']):+.4f}): "
          f"{'PASS' if b_path else 'FAIL'}")
    if not p_anchor_rerun:
        print("P-anchor-rerun FAILED: Exp 1 bar REFUSED (path belongs to a divergent rerun twin); "
              "bar readings above are reported as readings of the rerun, not of the shipped twin.")
        b_path = False

    # ---- Exp 1 plants ----
    try:
        spearman([0.0] * 5, shorts)
        p_zero_path = False
    except ValueError:
        p_zero_path = True
    print(f"\nP-zero (path): all-zero path refused by Spearman zero-variance rule: {p_zero_path}")
    shuffled = [path[SHUFFLE_PI[k]] for k in range(5)]
    rho_shuf_short = spearman(shuffled, shorts)
    rho_shuf_dmg = spearman(shuffled, damages)
    shuf_bar = (rho_shuf_short > BAR_RHO) and (rho_shuf_dmg > BAR_RHO)
    p_path_shuffle = not shuf_bar
    print(f"P-path-shuffle: pi={SHUFFLE_PI} path'={[round(x,4) for x in shuffled]} "
          f"rho(shortfall)={rho_shuf_short:+.4f} rho(damage)={rho_shuf_dmg:+.4f}; "
          f"conjunctive bar under plant: {shuf_bar} (plant flips to fail: {p_path_shuffle})")
    rho_neg_path = spearman(path, [-s for s in shorts])
    p_sign_path = abs(rho_neg_path + corr_path_short["rho"]) < 1e-12
    print(f"P-sign (path): Spearman(path,-shortfall)={rho_neg_path:+.4f} exact flip: {p_sign_path}")

    plants_ok = p_anchor_rerun and anchor_ref_ok and p_zero_exp2 and p_zero_path \
        and p_path_shuffle and p_sign_L and p_sign_path and p_repair_clip
    print(f"\nplants all flip as sealed: {plants_ok}")
    # rate_wave12 loads its own rate_wave10 module instance; the hunt's
    # executed counters live there, Exp 2's in this script's instance.
    print(f"executed (Exp2 instance): {rw.executed}")
    print(f"executed (hunt instance): {r12.rw.executed}")
    assert rw.executed["propagate"] > 0 and r12.rw.executed["propagate"] > 0

    supported = b_path and b_signed and plants_ok
    verdict = "SUPPORTED-on-cut" if supported else "OPEN"
    failing = []
    if not b_path_a:
        failing.append("B-PATH-a")
    if not b_path_b:
        failing.append("B-PATH-b")
    if not p_anchor_rerun:
        failing.append("P-anchor-rerun (Exp 1 refused)")
    if not b_signed_a:
        failing.append("B-SIGNED-a")
    if not b_signed_b:
        failing.append("B-SIGNED-b")
    if not b_signed_c:
        failing.append("B-SIGNED-c")
    if not plants_ok and p_anchor_rerun:
        failing.append("plants")
    print(f"\nVERDICT: B-PATH={'PASS' if b_path else 'FAIL'} B-SIGNED={'PASS' if b_signed else 'FAIL'} "
          f"-> loaded-history claim {verdict}" + (f"; failing: {failing}" if failing else ""))

    results = {
        "seal": "SEAL_S5B.md committed eed4fb3 before this code ran",
        "cut": {
            "twin_config": "soundlab/rate12_twin.json (shipped)",
            "flow_ref_config": "rate10_run.log FLOW full precision (== rate12_twin.json b1_cfg)",
            "g2_place_reading": "rate_wave10.place_scores(cfg,k)[1]",
            "path_coordinates": "(lnF, lnB, beta/0.35, gamma/0.7), Euclidean steps, incumbent trajectory",
            "bars": "B-PATH: rho(path,shortfall)>0.7 AND rho(path,damage)>0.7; "
                    "B-SIGNED: rho(L,shortfall)>0.7 AND inc_4<0 AND L_4<L_3 AND inc_3<inherited_3 AND L_2>inc_3",
        },
        "exp2_places": [
            {"k": k, "twin_g1": twin_scores[k][0], "twin_g2": twin_scores[k][1],
             "ref_g1": ref_scores[k][0], "ref_g2": ref_scores[k][1],
             "g2_shortfall": shorts[k], **decomp[k]} for k in range(5)
        ],
        "exp2_correlations": {"L_signed_cum": corr_L, "C_ref_upstream_cum_control": corr_C,
                              "damage": corr_dmg, "L_clipped": {"rho": rho_clip, "L_clipped": clipped}},
        "exp2_bars": {"B-SIGNED-a": b_signed_a, "B-SIGNED-b": b_signed_b,
                      "B-SIGNED-c": b_signed_c, "B-SIGNED": b_signed,
                      "load_drop_place4": L[3] - L[4], "shortfall_drop_place4": shorts[3] - shorts[4]},
        "exp1_rerun": {
            "winner_start": win_label,
            "start_scores": {lbl: hunt_results[lbl]["score"] for lbl in hunt_results},
            "start_paths": {lbl: hunt_results[lbl]["log"].length for lbl in hunt_results},
            "winner_hunt_path": hunt_path, "winner_refine_path": refine_path,
            "winner_path": path, "winner_log": win_log.snapshot(),
            "rerun_twin": {"f0": rerun_twin[0], "places": [list(p) for p in rerun_twin[1]],
                           "g1_score": rerun_g1, "anchor_readings": [rt_g1, rt_g2, rt_fl]},
            "shipped_twin_g1_recorded": twin_json["g1"],
            "exact_config_match": exact_match, "max_coord_diff": max_coord_diff,
        },
        "exp1_correlations": {"path_shortfall": corr_path_short, "path_damage": corr_path_dmg,
                              "path_own_recovery": corr_path_own, "path_inherited": corr_path_inh},
        "exp1_bars": {"B-PATH-a": b_path_a, "B-PATH-b": b_path_b, "B-PATH": b_path,
                      "conjunctive_min_rho": min(corr_path_short["rho"], corr_path_dmg["rho"])},
        "place3_separation": {"path_rank": path_ranks[3], "own_rank": own_ranks[3],
                              "inherited_rank": inh_ranks[3], "shortfall_rank": short_ranks[3],
                              "path": path[3], "own_recovery": owns[3], "inherited": inhs[3]},
        "plants": {
            "P-anchor-rerun": p_anchor_rerun, "P-anchor-ref": anchor_ref_ok,
            "P-anchor-readings_max_diff_printed": max_anchor_diff,
            "P-anchor-readings_max_diff_s5": max_s5_diff,
            "P-zero-exp2": p_zero_exp2, "P-zero-path-refused": p_zero_path,
            "P-path-shuffle": p_path_shuffle,
            "P-path-shuffle_rhos": [rho_shuf_short, rho_shuf_dmg],
            "P-sign-L": p_sign_L, "P-sign-path": p_sign_path,
            "P-repair-clip": p_repair_clip, "plants_all_ok": plants_ok,
        },
        "verdict": verdict, "failing_conjuncts": failing,
        "executed": rw.executed,
        "cache_sizes": {"noise_gain": len(r12._ng_cache), "pulse": len(r12._pulse_cache),
                        "g1": len(r12._g1_cache)},
        "wall_seconds": time.time() - T0,
    }
    out_json = HERE / "s5b_results.json"
    out_json.write_text(json.dumps(results, indent=2))
    stamp(f"wrote {out_json}")
    if CKPT.exists():
        CKPT.unlink()
        print("checkpoint removed after completed run (scratch state, not a reading)")

    make_chart(path, shorts, damages, L, owns, C,
               corr_path_short["rho"], corr_L["rho"])
    return results


def make_chart(path, shorts, damages, L, owns, C, rho_path, rho_L):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ks = list(range(5))
    fig, axes = plt.subplots(3, 1, figsize=(8.5, 9.5), sharex=False)
    axes[0].sharex(axes[1])
    for ax in (axes[0], axes[1]):
        ax.set_xlim(-0.6, 4.6)
        ax.set_xticks(ks)
    fig.suptitle("S5B: search-path length and signed excursion load vs G2 shortfall\n"
                 "(twin = v12 shape-fit, ref = FLOW_REF; readings via rate_wave10.place_scores)")

    ax = axes[0]
    ax.bar([k - 0.18 for k in ks], path, width=0.36, color="#4C72B0",
           label="path length (winning lineage, normalized coords)")
    ax.set_ylabel("path length")
    ax2 = ax.twinx()
    ax2.plot(ks, shorts, "o-", color="#C44E52", label="G2 shortfall (ref - twin)")
    ax2.axhline(0, color="#C44E52", lw=0.6, ls="--")
    ax2.set_ylabel("G2 shortfall", color="#C44E52")
    ax.set_title(f"A. Per-place path length vs shortfall  (Spearman rho = {rho_path:.2f}, bar > 0.7)")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8)

    ax = axes[1]
    colors = ["#55A868" if v < 0 else "#4C72B0" for v in owns]
    ax.bar(ks, owns, width=0.5, color=colors, label="signed increment inc_k = own recovery (green < 0 = repair)")
    ax.plot(ks, L, "o-", color="#8172B2", label="signed cumulative load L_k")
    ax.plot(ks, C, "s--", color="#937860", label="control C_k (ref-upstream cumulative damage)")
    ax2 = ax.twinx()
    ax2.plot(ks, shorts, "o-", color="#C44E52", label="G2 shortfall (ref - twin)")
    ax2.axhline(0, color="#C44E52", lw=0.6, ls="--")
    ax2.set_ylabel("G2 shortfall", color="#C44E52")
    ax.axhline(0, color="k", lw=0.6, ls="--")
    ax.set_ylabel("load (G2 units)")
    ax.set_title(f"B. Signed accumulation with repair at place 4  (Spearman rho(L, shortfall) = {rho_L:.2f})")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8)

    ax = axes[2]
    ax.scatter(path, damages, s=90, color="#4C72B0")
    for k in ks:
        ax.annotate(f"place {k}", (path[k], damages[k]), textcoords="offset points",
                    xytext=(6, 6), fontsize=9)
    ax.axhline(0, color="k", lw=0.6, ls="--")
    ax.set_xlabel("path length")
    ax.set_ylabel("joint excursion damage (ref upstream)")
    ax.set_title("C. Path length vs excursion damage, per place")

    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out = HERE / "shots" / "s5b_path_vs_shortfall.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=160)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""checkprice4.py — the hybrid the three failures point at, tested sealed.

v1 FAIL, v2 FAIL, v3 FAIL (kept as run; bars never loosened). What
the three runs jointly measured:

  - Plain COMBO ported: at p_fault=0.55 beats told-7 on score by
    ~1-2 with far fewer wrong-declares (3.9-6.7% vs ~14%); at
    p=0.30 loses on both (wrong 7.6-11.3% vs told-7 7.5-7.8%).
  - told-7's safety at low base rate comes from its menu order
    covering every family early. Info-pricing's gain is saving
    checks beyond coverage (COV-Q: 5.5-5.8 checks/clean vs 7.0).
  - Faithful closure-pull collapses at both base rates (14.5% /
    15.6% wrong): frequency pricing fails outside the deck too.
  - Mechanism: marginal q starves exclusive-coverage families;
    discounting q in stopping over-shrinks at low base rates.

Candidate (structurally different, not a variant tweak): a hard
COVERAGE FLOOR — no declaration until every fault family has had at
least one NARROW check (covers <= 2 families; broad checks like
plant/full-suite do not count toward the floor) — then COMBO-COV-Q
pricing beyond the floor. Order: cov order as in v2/v3.

SEALED BEFORE RUN (fresh seeds 137,139,149,151,157 x 800 rounds):
  S1 HYBRID wrong <= told-7 wrong at p_fault=0.30.
  S2 HYBRID wrong <= COMBO wrong at p_fault=0.55.
  S3 HYBRID score >= told-7 - 2 at p=0.30 and >= COMBO-FAM - 2 at p=0.55.
  S4 PLANT: HYBRID-BROADFLOOR (broad checks count toward the floor)
     wrong >= HYBRID wrong + 3pp at p=0.55. (floor is load-bearing)
  S5 HYBRID checks-on-clean <= 8.5 at p=0.30.

This is the last variant in this line today regardless of outcome:
three sealed failures plus this test is the result; shopping further
would be the closure pull measuring itself.

V=claim readings (clean/faulty x family) G=run-check/declare-tiered
TH=budget 100, wrong declare -150. TIER EMPIRICAL.
Model identical to v1-v3. EV sign cases asserted.
"""
import random, sys

SEEDS = (137, 139, 149, 151, 157)
ROUNDS = 800
BUDGET = 100
WRONG = 150
RIGHT_BONUS = 50

FAMILIES = ("SIGN", "BOUNDARY", "COVERAGE", "DERIV", "CONFLATE", "PAYOFF")
MENU = [
    ("book-close",    {"COVERAGE": 0.30},                          1),
    ("sign-check",    {"SIGN": 0.90},                              2),
    ("random-probe",  {"BOUNDARY": 0.40},                          2),
    ("plant",         {"SIGN": 0.35, "BOUNDARY": 0.35, "COVERAGE": 0.35,
                       "DERIV": 0.35, "CONFLATE": 0.35, "PAYOFF": 0.35}, 2),
    ("boundary-probe", {"BOUNDARY": 0.85},                         3),
    ("payoff-audit",  {"PAYOFF": 0.85},                            3),
    ("artifact-look", {"COVERAGE": 0.95},                          4),
    ("fd-gradient",   {"SIGN": 0.80, "DERIV": 0.40},               4),
    ("two-cut",       {"DERIV": 0.60, "CONFLATE": 0.50},           5),
    ("axiom-audit",   {"CONFLATE": 0.70},                          6),
    ("rederive",      {"DERIV": 0.90},                             7),
    ("full-suite",    {"SIGN": 0.50, "BOUNDARY": 0.50, "COVERAGE": 0.50,
                       "DERIV": 0.50, "CONFLATE": 0.50, "PAYOFF": 0.50}, 12),
]
N = len(MENU)
FAM_IDX = {f: i for i, f in enumerate(FAMILIES)}

def ev_single(c, q, W=WRONG):
    return -c + W * q

assert ev_single(2, 0.0) == -2.0
assert ev_single(2, 1.0) == 148.0

def run(seed, p_fault, order_mode, stop_mode, wrong_price=WRONG, fixed_n=7, floor_mode=None):
    """floor_mode: None | narrow (<=2-family checks count) | broad (any check counts)"""
    rng = random.Random(seed)
    reach = [0] * N
    split = [0] * N
    total = wrong = witnesses = 0
    checks_all = checks_clean = clean_rounds = 0
    for _ in range(ROUNDS):
        fault = rng.choice(FAMILIES) if rng.random() < p_fault else None
        score = BUDGET
        used = []
        fam_runs = [0] * len(FAMILIES)
        floor_runs = [0] * len(FAMILIES)
        outcome = None
        while outcome is None:
            q = [(1 + split[j]) / (2 + reach[j]) for j in range(N)]
            qbar_f = []
            for f in FAMILIES:
                qs = [q[j] for j in range(N) if f in MENU[j][1]]
                qbar_f.append(sum(qs) / len(qs))
            w = [(1 - qbar_f[i]) ** fam_runs[i] for i in range(len(FAMILIES))]
            q_eff = []
            for j in range(N):
                fams = MENU[j][1]
                disc = sum(w[FAM_IDX[f]] for f in fams) / len(fams)
                q_eff.append(q[j] * disc)
            remaining = [j for j in range(N) if j not in used]
            if order_mode == "fixed":
                order = remaining
            elif order_mode == "q":
                order = sorted(remaining, key=lambda j: -q[j])
            elif order_mode == "fam":
                order = sorted(remaining, key=lambda j: -(q_eff[j] / MENU[j][2]))
            else:  # cov
                order = sorted(remaining, key=lambda j: (
                    min(fam_runs[FAM_IDX[f]] for f in MENU[j][1]),
                    -(q_eff[j] / MENU[j][2])))
            floor_met = floor_mode is None or all(x >= 1 for x in floor_runs)
            if stop_mode == "fixed":
                if len(used) >= fixed_n:
                    break
            else:
                if floor_met:
                    qq = q if stop_mode == "info_raw" else (q_eff if order_mode in ("fam", "cov") else q)
                    best, surv, ev, spent = 0.0, 1.0, 0.0, 0
                    for j in order:
                        if spent + MENU[j][2] > score - 1:
                            break
                        spent += MENU[j][2]
                        ev += surv * ev_single(MENU[j][2], qq[j], wrong_price)
                        surv *= 1 - qq[j]
                        best = max(best, ev)
                    if best <= 0:
                        break
            if not order or score <= min(MENU[j][2] for j in order):
                break
            j = order[0]
            used.append(j)
            for f in MENU[j][1]:
                fam_runs[FAM_IDX[f]] += 1
                if floor_mode == "broad" or (floor_mode == "narrow" and len(MENU[j][1]) <= 2):
                    floor_runs[FAM_IDX[f]] += 1
            score -= MENU[j][2]
            reach[j] += 1
            caught = fault is not None and fault in MENU[j][1] and rng.random() < MENU[j][1][fault]
            if caught:
                split[j] += 1
                outcome = "WITNESS"
            elif score <= 0:
                outcome = "BROKE"
        checks_all += len(used)
        if fault is None:
            clean_rounds += 1
            checks_clean += len(used)
        if outcome is None:
            if fault is None:
                outcome = "RIGHT"
                score += RIGHT_BONUS
            else:
                outcome = "WRONG"
                score -= WRONG
        total += score
        wrong += outcome == "WRONG"
        witnesses += outcome == "WITNESS"
    return {"score": total / ROUNDS, "wrong": wrong / ROUNDS,
            "witness": witnesses / ROUNDS, "checks": checks_all / ROUNDS,
            "checks_clean": checks_clean / max(clean_rounds, 1)}

def agg(rows, k):
    return sum(r[k] for r in rows) / len(rows)

STRATEGIES = [
    ("told-7",           dict(order_mode="fixed", stop_mode="fixed", fixed_n=7)),
    ("COMBO",            dict(order_mode="q", stop_mode="info")),
    ("COMBO-FAM",        dict(order_mode="fam", stop_mode="info")),
    ("HYBRID",           dict(order_mode="cov", stop_mode="info_raw", floor_mode="narrow")),
    ("HYBRID-BROADFLOOR", dict(order_mode="cov", stop_mode="info_raw", floor_mode="broad")),
]

results = {}
for p_fault in (0.55, 0.30):
    print(f"\n=== p_fault = {p_fault} ===")
    print(f"{'strategy':20s} {'score':>7s} {'wrong':>7s} {'witness':>8s} {'checks':>7s} {'chk/clean':>10s}")
    for name, kw in STRATEGIES:
        rows = [run(s, p_fault, **kw) for s in SEEDS]
        results[(p_fault, name)] = rows
        print(f"{name:20s} {agg(rows,'score'):7.1f} {agg(rows,'wrong'):7.1%} "
              f"{agg(rows,'witness'):8.1%} {agg(rows,'checks'):7.2f} {agg(rows,'checks_clean'):10.2f}")

def R(p, name, k):
    return agg(results[(p, name)], k)

checks = [
    ("S1 HYBRID wrong <= told-7 wrong (p=0.30)",
     R(0.30, "HYBRID", "wrong") <= R(0.30, "told-7", "wrong")),
    ("S2 HYBRID wrong <= COMBO wrong (p=0.55)",
     R(0.55, "HYBRID", "wrong") <= R(0.55, "COMBO", "wrong")),
    ("S3 HYBRID score >= told-7-2 (p=0.30) and >= COMBO-FAM-2 (p=0.55)",
     R(0.30, "HYBRID", "score") >= R(0.30, "told-7", "score") - 2
     and R(0.55, "HYBRID", "score") >= R(0.55, "COMBO-FAM", "score") - 2),
    ("S4 PLANT BROADFLOOR wrong >= HYBRID wrong + 3pp (p=0.55)",
     R(0.55, "HYBRID-BROADFLOOR", "wrong") >= R(0.55, "HYBRID", "wrong") + 0.03),
    ("S5 HYBRID checks-on-clean <= 8.5 (p=0.30)",
     R(0.30, "HYBRID", "checks_clean") <= 8.5),
]
print()
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
print("verdict:", "PASS" if all(ok for _, ok in checks) else "FAIL")
sys.exit(0 if all(ok for _, ok in checks) else 1)

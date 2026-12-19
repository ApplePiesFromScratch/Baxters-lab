#!/usr/bin/env python3
"""checkprice3.py — sealed test of the candidate v2's data pointed at.

History, kept as run (RIGOR 4/5 — failures recorded, bars never loosened):
  v1 FAIL: COMBO beat told-7 at p_fault=0.55 (89.5 vs 87.7) but lost
     at p=0.30 (103.7 vs 109.1, wrong 11.3% vs 7.4%); COMBO-FAM won
     score, leaked wrongs; my closure port was unfaithful.
  v2 FAIL: Q3 PASS — faithful closure-pull collapses (wrong 14.5% vs
     COMBO-COV 5.8% at p=0.55): the closure finding transfers, v1's
     P3 failure was the port. Q1/Q2 FAIL — coverage-first ordering
     with discounted stopping (COMBO-COV) still leaked at p=0.30
     (wrong 9.4% vs told-7 7.8%). Q5 FAIL — raw-q stopping was
     slightly worse at p=0.55 (6.5% vs 5.8%) but better at p=0.30
     (7.5% vs 9.4%): the discount over-shrinks when base rates are
     low. The candidate the v2 data points at is COMBO-COV-Q:
     coverage-first order, value-density within family tier, stopping
     priced on raw q. It beat told-7 at p=0.30 on score and wrong
     (109.1/7.5% vs 108.4/7.8%) — post-hoc. This file tests it sealed.

SEALED BEFORE RUN (fresh seeds 107,109,113,127,131 x 800 rounds):
  R1 COMBO-COV-Q wrong <= told-7 wrong at p_fault=0.30.
  R2 COMBO-COV-Q score >= told-7 at p=0.30 and >= COMBO-FAM - 1 at p=0.55.
  R3 COMBO-COV-Q wrong <= COMBO wrong at p=0.55.
  R4 PLANT: plant15 on COMBO-COV-Q wrong > 20% at p=0.55.
  R5 COMBO-COV-Q checks-on-clean < 7.0 at p=0.30 (saves work vs told-7).

V=claim readings (clean/faulty x family) G=run-check/declare-tiered
TH=budget 100, wrong declare -150. TIER EMPIRICAL.
Model identical to v1/v2. EV sign cases asserted.
"""
import random, sys

SEEDS = (107, 109, 113, 127, 131)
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

def run(seed, p_fault, order_mode, stop_mode, wrong_price=WRONG, fixed_n=7):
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
            if stop_mode == "fixed":
                if len(used) >= fixed_n:
                    break
            else:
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
    ("told-7",      dict(order_mode="fixed", stop_mode="fixed", fixed_n=7)),
    ("COMBO",       dict(order_mode="q", stop_mode="info")),
    ("COMBO-FAM",   dict(order_mode="fam", stop_mode="info")),
    ("COMBO-COV-Q", dict(order_mode="cov", stop_mode="info_raw")),
    ("plant15",     dict(order_mode="cov", stop_mode="info_raw", wrong_price=15)),
]

results = {}
for p_fault in (0.55, 0.30):
    print(f"\n=== p_fault = {p_fault} ===")
    print(f"{'strategy':14s} {'score':>7s} {'wrong':>7s} {'witness':>8s} {'checks':>7s} {'chk/clean':>10s}")
    for name, kw in STRATEGIES:
        rows = [run(s, p_fault, **kw) for s in SEEDS]
        results[(p_fault, name)] = rows
        print(f"{name:14s} {agg(rows,'score'):7.1f} {agg(rows,'wrong'):7.1%} "
              f"{agg(rows,'witness'):8.1%} {agg(rows,'checks'):7.2f} {agg(rows,'checks_clean'):10.2f}")

def R(p, name, k):
    return agg(results[(p, name)], k)

checks = [
    ("R1 COMBO-COV-Q wrong <= told-7 wrong (p=0.30)",
     R(0.30, "COMBO-COV-Q", "wrong") <= R(0.30, "told-7", "wrong")),
    ("R2 COMBO-COV-Q score >= told-7 (p=0.30) and >= COMBO-FAM-1 (p=0.55)",
     R(0.30, "COMBO-COV-Q", "score") >= R(0.30, "told-7", "score")
     and R(0.55, "COMBO-COV-Q", "score") >= R(0.55, "COMBO-FAM", "score") - 1),
    ("R3 COMBO-COV-Q wrong <= COMBO wrong (p=0.55)",
     R(0.55, "COMBO-COV-Q", "wrong") <= R(0.55, "COMBO", "wrong")),
    ("R4 PLANT plant15 wrong > 20% (p=0.55)",
     R(0.55, "plant15", "wrong") > 0.20),
    ("R5 COMBO-COV-Q checks-on-clean < 7.0 (p=0.30)",
     R(0.30, "COMBO-COV-Q", "checks_clean") < 7.0),
]
print()
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
print("verdict:", "PASS" if all(ok for _, ok in checks) else "FAIL")
sys.exit(0 if all(ok for _, ok in checks) else 1)

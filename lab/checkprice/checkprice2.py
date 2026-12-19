#!/usr/bin/env python3
"""checkprice2.py — v1 failed two bars; this restates with the case.

v1 (checkprice.py, seeds 61..79) verdict FAIL, kept as run:
  P1 PASS  COMBO 89.5 >= told-7 87.7 at p_fault=0.55 (thin)
  P2 FAIL  COMBO-FAM score 95.5 >= COMBO 89.5 but wrong 5.9% > 3.9%
  P3 FAIL  closure-pull wrong 4.5%, did not collapse
  P4 PASS  plant15 wrong 51.8%
  At p_fault=0.30 COMBO lost to told-7 outright (103.7 vs 109.1,
  wrong 11.3% vs 7.4%).

Two cases moved the restatement (RIGOR 4: record failure, restate
correctly, own plant; bars not loosened):

  Case A — starvation. Learned q_j is a MARGINAL catch rate:
  q_j = P(fault in j's families) * p_j. Ordering by q_j therefore
  orders partly by family frequency, not conditional value. In the
  game most probes could split most pairs; here coverage is
  exclusive, so low-frequency families (PAYOFF) get starved and
  their faults ship. Fix candidate: coverage before depth — a check
  covering an untouched family outranks a second check in a covered
  family (COMBO-COV). Also suspect: discounting q inside the
  STOPPING rule leaks (P2's extra wrongs); COMBO-COV-Q discounts
  only the order, stops on raw q.

  Case B — my closure port was unfaithful. fun.py's adaptive rule:
  THETA-WRONG +3, THETA-RIGHT -1, WITNESS no update. My v1 port used
  +1.5 / -0.25 plus a +0.1 witness nudge the original does not have —
  softer and self-correcting. P3 may have failed on the port, not
  the finding. v2 ports faithfully (+3 / -1 / witness 0).

SEALED BEFORE RUN (fresh seeds 83,89,97,101,103 x 800 rounds):
  Q1 COMBO-COV wrong <= told-7 wrong at p_fault=0.30.
  Q2 COMBO-COV score >= told-7 at p=0.30, and >= COMBO-FAM - 1 at p=0.55.
  Q3 closure-faithful wrong >= COMBO-COV wrong + 5pp at p=0.55.
     (if this fails too, closure-pull is deck-specific; report that)
  Q4 PLANT: plant15 (on COMBO-COV) wrong > 20% at p=0.55.
  Q5 COMBO-COV-Q wrong <= COMBO-COV wrong at p=0.55.
     (discount-in-stopping is the leak P2 measured)

V=claim readings (clean/faulty x family) G=run-check/declare-tiered
TH=budget 100, wrong declare -150. TIER EMPIRICAL.
Model identical to v1 (same menu, families, scoring); only the
strategies under test change. EV sign cases asserted as in v1.
"""
import random, sys

SEEDS = (83, 89, 97, 101, 103)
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
    """order_mode: fixed|q|fam|cov ; stop_mode: fixed|info|info_raw|closure"""
    rng = random.Random(seed)
    reach = [0] * N
    split = [0] * N
    th = 5.0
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
            else:  # cov: untouched family first, then value density
                order = sorted(remaining, key=lambda j: (
                    min(fam_runs[FAM_IDX[f]] for f in MENU[j][1]),
                    -(q_eff[j] / MENU[j][2])))
            if stop_mode == "fixed":
                if len(used) >= fixed_n:
                    break
            elif stop_mode == "closure":
                if len(used) >= max(2, round(th)):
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
                if stop_mode == "closure":
                    th = max(2.0, th - 1.0)   # faithful: -1 (50/50)
            else:
                outcome = "WRONG"
                score -= WRONG
                if stop_mode == "closure":
                    th += 3.0                  # faithful: +3 (150/50 capped)
        total += score
        wrong += outcome == "WRONG"
        witnesses += outcome == "WITNESS"
    return {"score": total / ROUNDS, "wrong": wrong / ROUNDS,
            "witness": witnesses / ROUNDS, "checks": checks_all / ROUNDS,
            "checks_clean": checks_clean / max(clean_rounds, 1)}

def agg(rows, k):
    return sum(r[k] for r in rows) / len(rows)

STRATEGIES = [
    ("told-7",          dict(order_mode="fixed", stop_mode="fixed", fixed_n=7)),
    ("COMBO",           dict(order_mode="q", stop_mode="info")),
    ("COMBO-FAM",       dict(order_mode="fam", stop_mode="info")),
    ("COMBO-COV",       dict(order_mode="cov", stop_mode="info")),
    ("COMBO-COV-Q",     dict(order_mode="cov", stop_mode="info_raw")),
    ("closure-faithful", dict(order_mode="fixed", stop_mode="closure")),
    ("plant15",         dict(order_mode="cov", stop_mode="info", wrong_price=15)),
]

results = {}
for p_fault in (0.55, 0.30):
    print(f"\n=== p_fault = {p_fault} ===")
    print(f"{'strategy':18s} {'score':>7s} {'wrong':>7s} {'witness':>8s} {'checks':>7s} {'chk/clean':>10s}")
    for name, kw in STRATEGIES:
        rows = [run(s, p_fault, **kw) for s in SEEDS]
        results[(p_fault, name)] = rows
        print(f"{name:18s} {agg(rows,'score'):7.1f} {agg(rows,'wrong'):7.1%} "
              f"{agg(rows,'witness'):8.1%} {agg(rows,'checks'):7.2f} {agg(rows,'checks_clean'):10.2f}")

def R(p, name, k):
    return agg(results[(p, name)], k)

checks = [
    ("Q1 COMBO-COV wrong <= told-7 wrong (p=0.30)",
     R(0.30, "COMBO-COV", "wrong") <= R(0.30, "told-7", "wrong")),
    ("Q2 COMBO-COV score >= told-7 (p=0.30) and >= COMBO-FAM-1 (p=0.55)",
     R(0.30, "COMBO-COV", "score") >= R(0.30, "told-7", "score")
     and R(0.55, "COMBO-COV", "score") >= R(0.55, "COMBO-FAM", "score") - 1),
    ("Q3 closure-faithful wrong >= COMBO-COV wrong + 5pp (p=0.55)",
     R(0.55, "closure-faithful", "wrong") >= R(0.55, "COMBO-COV", "wrong") + 0.05),
    ("Q4 PLANT plant15 wrong > 20% (p=0.55)",
     R(0.55, "plant15", "wrong") > 0.20),
    ("Q5 COMBO-COV-Q wrong <= COMBO-COV wrong (p=0.55)",
     R(0.55, "COMBO-COV-Q", "wrong") <= R(0.55, "COMBO-COV", "wrong")),
]
print()
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
print("verdict:", "PASS" if all(ok for _, ok in checks) else "FAIL")
sys.exit(0 if all(ok for _, ok in checks) else 1)

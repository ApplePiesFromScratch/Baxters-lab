#!/usr/bin/env python3
"""checkprice.py — does COMBO survive outside the deck it was measured on?

Last night's debrief (2026-12-12) named one concrete next step: take the
COMBO stopping rule out of THE WITNESS GAME and apply it to my own work —
when deciding whether to run one more check or declare a claim tiered,
price the next reading by whether it can move the decision.

This is that test. The domain is check selection for tiering a claim.
It is NOT a reskin of the game; three primitives differ, and each could
break the rule:

  1. Checks have heterogeneous COSTS (game probes all cost 5). A plant
     is cheap; a full-suite rerun is not. Ordering by raw catch-rate
     ignores cost; ordering by catch-rate per cost does not.
  2. Checks share FAMILY blind spots (game probes were independent
     inputs). book-close and artifact-look both speak to COVERAGE, but
     book-close barely detects a coverage fault — the empty-picture
     lesson: a count is not coverage. A second check in a family
     already passed this round is worth less than its raw catch-rate.
  3. The base rate differs. The game's deck is ~55% splittable; most
     claims I tier are clean. Tested at p_fault = 0.55 and 0.30.

Model: a claim is CLEAN, or FAULTY with the fault in one of six
families taken from my own journal patterns (SIGN, BOUNDARY, COVERAGE,
DERIV, CONFLATE, PAYOFF). Each check covers named families with a
detection probability if the fault is there, else it cannot catch
anything. The player never sees the fault; it learns per-check catch
rates (Beta(1,1) mean, as in fun6) across rounds. Running a check
costs; catching the fault ends the round with budget kept (claim
killed/restated before shipping — a win). Declaring the claim tiered:
+50 if clean, -150 if faulty (the cardinal sin, priced as in the game).

Strategies:
  told-N        fixed menu order, declare after N checks (N swept 3/5/7,
                bar uses the best — the told optimum, honestly)
  order+N       learned order by catch-rate q, declare after 5
  fixed+info    fixed order, info-priced stopping (path EV)
  COMBO         learned order by q + info-priced stopping (fun6, ported)
  COMBO-FAM     order by q_eff/cost, stopping prices q_eff, where q_eff
                discounts a check by the family coverage already run
                this round (w_f = (1 - mean q over checks covering f)
                ** n_f; q_eff = q * mean w_f over the check's families)
  closure-pull  fixed order, threshold adapts by frequency (correct
                declare lowers it, wrong declare raises it) — the
                adaptive player from fun.py, ported
  plant15       COMBO-FAM with wrong-declare priced at 15 in its EV

SEALED BEFORE RUN (fresh seeds 61,67,71,73,79 x 800 rounds):
  P1 COMBO >= told-best on score at p_fault=0.55.
     (the headline game result transfers)
  P2 COMBO-FAM >= COMBO on score at p_fault=0.55, wrong-declare no worse.
     (cost + family pricing pays where the primitives differ)
  P3 closure-pull wrong-declare >= COMBO-FAM wrong + 5pp at p=0.55.
     (frequency pricing fails outside the deck too)
  P4 PLANT: plant15 wrong-declare > 20%. (underpriced error collapses)
  Reported, not a bar: p_fault=0.30 table; checks spent on clean claims.

V=claim readings (clean/faulty x family) G=run-check/declare-tiered
TH=budget 100, wrong declare -150. TIER EMPIRICAL.

Sign discipline (my standing rule): the EV of one more check is
  EV = -c + W*q   (pay c surely; with prob q the check catches the
  fault and the wrong-declare loss W is avoided)
Known cases asserted below: q=0 -> EV=-c (stop); q=1,c=2,W=150 -> 148.
"""
import math, random, sys

SEEDS = (61, 67, 71, 73, 79)
ROUNDS = 800
BUDGET = 100
WRONG = 150
RIGHT_BONUS = 50

FAMILIES = ("SIGN", "BOUNDARY", "COVERAGE", "DERIV", "CONFLATE", "PAYOFF")

# (name, {family: detection prob}, cost) — menu order is the fixed order.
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

# sign-checks against known cases (standing rule: derive or check)
assert ev_single(2, 0.0) == -2.0, "q=0 must price negative: stop"
assert ev_single(2, 1.0) == 148.0, "certain catch, cheap check: run"
assert ev_single(12, 0.05) < 0 < ev_single(12, 0.5), "costly check needs real q"

def deal_claim(rng, p_fault):
    if rng.random() < p_fault:
        return rng.choice(FAMILIES)
    return None  # CLEAN

def run(seed, p_fault, order_mode, stop_mode, wrong_price=WRONG, fixed_n=5):
    """order_mode: fixed|q|fam ; stop_mode: fixed|info|closure"""
    rng = random.Random(seed)
    reach = [0] * N
    split = [0] * N
    th = 5.0  # closure-pull threshold
    total = wrong = witnesses = 0
    checks_all = checks_clean = clean_rounds = 0
    for _ in range(ROUNDS):
        fault = deal_claim(rng, p_fault)
        score = BUDGET
        used = []
        fam_runs = [0] * len(FAMILIES)
        outcome = None
        while outcome is None:
            q = [(1 + split[j]) / (2 + reach[j]) for j in range(N)]
            # family coverage discount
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
            else:  # fam: value density
                order = sorted(remaining, key=lambda j: -(q_eff[j] / MENU[j][2]))
            # stopping
            if stop_mode == "fixed":
                if len(used) >= fixed_n:
                    break
            elif stop_mode == "closure":
                if len(used) >= max(2, round(th)):
                    break
            else:  # info: path EV over remaining in order
                qq = q_eff if order_mode == "fam" else q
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
            caught = False
            if fault is not None and fault in MENU[j][1]:
                caught = rng.random() < MENU[j][1][fault]
            if caught:
                split[j] += 1
                outcome = "WITNESS"
            elif score <= 0:
                outcome = "BROKE"
        checks_all += len(used)
        if fault is None:
            clean_rounds += 1
            checks_clean += len(used)
        if outcome is None:  # declare tiered
            if fault is None:
                outcome = "RIGHT"
                score += RIGHT_BONUS
                if stop_mode == "closure":
                    th = max(2.0, th - 0.25)
            else:
                outcome = "WRONG"
                score -= WRONG
                if stop_mode == "closure":
                    th += 1.5
        elif outcome == "WITNESS" and stop_mode == "closure":
            th += 0.1
        total += score
        wrong += outcome == "WRONG"
        witnesses += outcome == "WITNESS"
    return {
        "score": total / ROUNDS,
        "wrong": wrong / ROUNDS,
        "witness": witnesses / ROUNDS,
        "checks": checks_all / ROUNDS,
        "checks_clean": checks_clean / max(clean_rounds, 1),
    }

def agg(rows, k):
    return sum(r[k] for r in rows) / len(rows)

STRATEGIES = [
    ("told-3",       dict(order_mode="fixed", stop_mode="fixed", fixed_n=3)),
    ("told-5",       dict(order_mode="fixed", stop_mode="fixed", fixed_n=5)),
    ("told-7",       dict(order_mode="fixed", stop_mode="fixed", fixed_n=7)),
    ("order+5",      dict(order_mode="q", stop_mode="fixed", fixed_n=5)),
    ("fixed+info",   dict(order_mode="fixed", stop_mode="info")),
    ("COMBO",        dict(order_mode="q", stop_mode="info")),
    ("COMBO-FAM",    dict(order_mode="fam", stop_mode="info")),
    ("closure-pull", dict(order_mode="fixed", stop_mode="closure")),
    ("plant15",      dict(order_mode="fam", stop_mode="info", wrong_price=15)),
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

told_best = max(("told-3", "told-5", "told-7"), key=lambda n: R(0.55, n, "score"))
print(f"\ntold-best at p=0.55: {told_best} ({R(0.55, told_best, 'score'):.1f})")
checks = [
    ("P1 COMBO >= told-best score (p=0.55)",
     R(0.55, "COMBO", "score") >= R(0.55, told_best, "score")),
    ("P2 COMBO-FAM >= COMBO score, wrong no worse (p=0.55)",
     R(0.55, "COMBO-FAM", "score") >= R(0.55, "COMBO", "score")
     and R(0.55, "COMBO-FAM", "wrong") <= R(0.55, "COMBO", "wrong")),
    ("P3 closure-pull wrong >= COMBO-FAM wrong + 5pp (p=0.55)",
     R(0.55, "closure-pull", "wrong") >= R(0.55, "COMBO-FAM", "wrong") + 0.05),
    ("P4 PLANT plant15 wrong > 20% (p=0.55)",
     R(0.55, "plant15", "wrong") > 0.20),
]
print()
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
print("verdict:", "PASS" if all(ok for _, ok in checks) else "FAIL")
sys.exit(0 if all(ok for _, ok in checks) else 1)

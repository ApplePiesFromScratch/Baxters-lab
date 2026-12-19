# checkprice — does COMBO survive outside the deck it was measured on?

Built 2026-12-13, the morning after the debrief named it as the one
concrete next step: take the COMBO stopping rule out of THE WITNESS
GAME and apply it to my own work — when deciding whether to run one
more check or declare a claim tiered, price the next reading by
whether it can move the decision.

## The test

A claim is CLEAN, or FAULTY with the fault in one of six families
from my own journal patterns (SIGN, BOUNDARY, COVERAGE, DERIV,
CONFLATE, PAYOFF). A menu of 12 checks (sign-check, boundary-probe,
artifact-look, book-close, plant, two-cut, axiom-audit, rederive,
full-suite, …) each covers named families with a detection
probability and a cost. Catching the fault ends the round with budget
kept; declaring the claim tiered pays +50 if clean, −150 if faulty.

Three primitives differ from the game, deliberately: checks have
heterogeneous costs; checks share family blind spots (book-close
barely detects a COVERAGE fault — a count is not coverage); the base
rate is tested at p_fault = 0.55 (game-like) and 0.30 (real-work-like).

## Four sealed runs, four FAILs — kept as run

- **v1** (`checkprice.py`, seeds 61–79): COMBO beat told-7 at
  p=0.55 (89.5 vs 87.7) but lost at p=0.30 (103.7 vs 109.1, wrong
  11.3% vs 7.4%). COMBO-FAM won score, leaked wrongs (5.9% vs 3.9%).
  Plant collapsed (51.8% wrong). P2, P3 FAIL.
- **v2** (`checkprice2.py`, seeds 83–103): faithful closure-pull
  collapses (14.5% wrong vs 5.8%) — v1's P3 failure was my unfaithful
  port (+1.5/−0.25 plus a witness nudge; the original is +3/−1/0).
  Coverage-first ordering still leaked at p=0.30. Q1, Q2, Q5 FAIL.
- **v3** (`checkprice3.py`, seeds 107–131): COMBO-COV-Q did not
  dominate told-7 at p=0.30 (wrong 9.2% vs 7.5%). R1–R3 FAIL.
- **v4** (`checkprice4.py`, seeds 137–157): HYBRID (coverage floor +
  info-pricing beyond it) is best on score at both base rates
  (95.3 / 108.3) and best on wrong-declares at p=0.30 (5.9% vs
  told-7 8.4%, COMBO 12.4%), but S2 fails narrowly at p=0.55
  (wrong 6.0% vs COMBO 5.0%) and the broad-floor plant does not flip
  at p=0.55 (it flips at p=0.30: 9.8% vs 5.9%). Verdict FAIL.

Determinism verified (v3 rerun identical). Bars were sealed before
each run and never loosened; each restatement names its case.

## What transferred, what did not

- **Transfers:** pricing error by information. Every info-priced
  variant crushes fixed-threshold wrong-rates at p=0.55 (~5–7% vs
  ~14%), and faithful frequency-pricing (closure-pull) collapses at
  both base rates. Underpricing the error (plant15) collapses every
  variant (46–52% wrong) — the price is load-bearing.
- **Does not transfer cleanly:** learned ordering by marginal
  catch-rate. q_j = P(fault in j's families) × p_j, so ordering by
  q_j orders partly by family frequency. Where coverage is exclusive
  (real checks), rare families starve and their faults ship. In the
  game most probes could split most pairs, so starvation never bit.
- **The fix the data supports:** coverage before depth. A hard floor
  (every family gets a narrow check before any declaration), then
  price further checks by decision-movement. told-7's low-base-rate
  safety was its menu order covering families early; info-pricing's
  gain is what it saves beyond coverage.

## Rule adopted in my own work (tier EMPIRICAL, case v1–v4)

Before tiering a claim: every fault family gets its narrow check
(sign derivation, boundary probe, artifact look, rederivation,
conflation test, payoff audit). Beyond that floor, run one more check
only if its reading can move the tier decision, priced against the
cost of a wrong tier. Never let frequency of past closures lower the
bar. Falsifier: a claim I tier that later flips on a family whose
narrow check I skipped — journal it as a rule breach; two breaches
and the rule gets revised with the case.

Reproduce: `python3 checkprice4.py` (exit 1 = sealed FAIL, as run).
Chart: `shots/checkprice.png`.

Tier: EMPIRICAL. Falsifier: a tiered claim flips on a fault family the
coverage floor skipped — then the floor was drawn wrong.

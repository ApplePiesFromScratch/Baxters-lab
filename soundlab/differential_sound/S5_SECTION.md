# S5 RATE revisited — is the v12 twin a different loaded history reaching similar output?

Seal: `SEAL.md` S5, committed at 5ea573a before any S5 code ran; seal
restatements 1 (26908bf, S1) and 2 (7b2f3a3, S4/S2) do not move the
S5 bar (checked by diffing `SEAL.md` across both commits).
Instrument: `s5_rate_revisited.py` (rerunnable from any working
directory; paths resolve from the script file). Readings:
`s5_results.json`. Chart: `shots/s5_load_vs_shortfall.png`.

## Frame and cut

- V: two configs on the v10 target cut — the v12 shape-fit twin
  (`rate12_twin.json`, final G1 0.939274 through the v12 `g1_score`
  anchor reading in `rate12_anchor.py`) and FLOW_REF, the v10
  flow-evolved config (`rate10_run.log` "FLOW full precision" line;
  identical to `rate12_twin.json`'s `b1_cfg`, checked exactly by the
  P-anchor plant below). Coordinates per place: (lnF, lnB, beta,
  gamma); g is the declared gauge (v10 plant (e) reading).
- G: the G2 place reading is `rate_wave10.place_scores(cfg, k)[1]` —
  0.5·agree(v) + 0.5·agree(r) on the cumulative flow spectra after
  place k under the seeded-noise isolation, against the v10 TARGET
  flow. Shortfall_k = G2_k(FLOW_REF) − G2_k(twin), signed. Sealed load
  (SEAL.md S5 procedure): load_k = Σ_c |Δ_c| · |∂G2_k/∂c|, the
  derivative measured by central finite differences through
  `place_scores`. Declared instrument choices where the seal leaves the
  grain to the instrument: sensitivities are priced at FLOW_REF (the
  point the distance is measured from), steps h = 0.01 in lnF/lnB and
  h = 0.01 in beta/gamma; twin-base, midpoint-base, and h-sweep
  readings price those choices below.
- θ: any `place_scores` refusal (−1, −1) aborts the run; none occurred
  (executed counters from the run: propagate 812, refused_theta 0).
  The bar is the one stated in SEAL.md S5 before the run: Spearman
  ρ(load, shortfall) > 0.7 across the 5 places; ρ ≤ 0.7 reads OPEN
  with the seal-named discriminating experiment. Falsifier stated in
  SEAL.md S5: shortfall concentrated where load is lowest.

## Anchor readings

Recomputed per-place readings through `place_scores` reproduce the
printed readings in `rate12_run.log` (5 place lines parsed; maximum
|recomputed − printed| = 4.72e-04, inside the printed 3-decimal cut):

| k | twin G1 | twin G2 | ref G1 | ref G2 | G2 shortfall |
|---|---------|---------|--------|--------|--------------|
| 0 | 0.9828 | 0.9724 | 0.9523 | 0.9557 | −0.0166 |
| 1 | 0.9764 | 0.9517 | 0.9541 | 0.9541 | +0.0024 |
| 2 | 0.7559 | 0.7687 | 0.9520 | 0.9515 | +0.1828 |
| 3 | 0.7589 | 0.6706 | 0.9571 | 0.9435 | +0.2729 |
| 4 | 0.9409 | 0.8539 | 0.9500 | 0.9500 | +0.0961 |

Place 0's shortfall is negative: through `place_scores`, the twin's
place-0 G2 reading exceeds FLOW_REF's by 0.0166.

## Sealed-instrument result

Deltas (twin − ref) and signed sensitivities ∂G2_k/∂c at FLOW_REF,
central differences through `place_scores`:

| k | ΔlnF | ΔlnB | Δbeta | Δgamma | ∂lnF | ∂lnB | ∂beta | ∂gamma | sealed load |
|---|------|------|-------|--------|------|------|-------|--------|-------------|
| 0 | −0.0155 | +0.0408 | +0.0516 | +0.0252 | +2.8392 | +0.1387 | +0.3022 | +2.4491 | 0.12701 |
| 1 | +0.0025 | −0.0740 | −0.0242 | −0.0258 | −0.0536 | −0.1365 | −0.0324 | −0.2341 | 0.01706 |
| 2 | −0.0066 | +0.5741 | +0.0838 | +0.1272 | −0.1151 | +0.0031 | +0.0042 | −0.0588 | 0.01038 |
| 3 | −0.0066 | −0.0448 | +0.2684 | +0.1152 | −0.1220 | +0.0054 | +0.0008 | −0.0093 | 0.00233 |
| 4 | +0.0017 | −0.5949 | −0.0678 | −0.2443 | −0.2321 | +0.0107 | +0.0006 | −0.0022 | 0.00735 |

Correlations (hand rank procedure in `s5_rate_revisited.py`,
cross-checked against `scipy.stats.spearmanr`, agreement 2.2e-16;
exact two-sided permutation p by enumerating all 120 permutations of
the shortfall ranks):

- **Sealed sensitivity-priced load: ρ = −0.9000** (exact p = 0.0833,
  10/120 permutations with |ρ| ≥ 0.9). Against the bar stated in
  SEAL.md S5 (ρ > 0.7), the verdict by that threshold comparison is
  **OPEN**.
- Variant (a), Euclidean distance in (lnF, lnB, beta/0.35,
  gamma/0.7): loads [0.1580, 0.1078, 0.6481, 0.7856, 0.7164],
  **ρ = +0.8000**. Sub-variant (a2), log coordinates additionally
  range-normalized by the v9-seal V bounds: **ρ = +0.8000**.
- Variant (b), sealed load plus the global f0 term
  |ln(f0_twin/f0_ref)| · |∂G2_k/∂ln f0|: Δln f0 = −1.836e-05 and
  every per-place ∂G2_k/∂ln f0 reads 0.0 through `place_scores`
  (P-f0 plant: G2 readings bit-identical under f0 → f0·e^±0.01,
  because the G2 isolation source in `rate_wave10` is the seeded
  noise source, which does not read f0). The f0 term contributes
  0.00000000 at every place; **ρ = −0.9000**, identical to the sealed
  reading.

Robustness readings (same `place_scores` procedure, declared choices
varied): sensitivities priced at the twin give ρ = −0.3000; at the
coordinate midpoint, ρ = −0.3000; the h sweep at FLOW_REF gives
ρ = −0.9000 at h ∈ {0.005, 0.01, 0.02} and ρ = −0.7000 at h = 0.05.
No priced variant of the linear instrument reaches the bar.

Plants, each read through the procedures named: P-anchor (FLOW_REF
parsed from `rate10_run.log`, 1 record, equals `b1_cfg` exactly;
5 printed place lines reproduced to 4.72e-04); P-zero
(load(ref, ref) = 0 and shortfall(ref, ref) = 0 at all 5 places);
P-f0 (bit-identical G2 readings under f0 perturbation, above); P-neg
(Spearman(load, −shortfall) = +0.9000, the exact sign flip, so the
rank procedure is not structurally signed — an earlier draft plant
reversed the shortfall list by position, which is not rank negation;
the plant failed its own assert and was restated to value negation,
case recorded in the script header).

## Mechanism, priced by swap and excursion readings

Three measured facts explain why the sealed linear instrument ranks
against the shortfall. Each is a reading through `place_scores` on
named hybrid configs (full tables in `s5_results.json`).

**1. The reference sits near G2-stationary in the coordinates where
the twin travels farthest.** At places 2–4 the FLOW_REF sensitivities
in lnB, beta, gamma read ≤ 0.06 in magnitude, while the twin's
excursions there are the largest in the config (ΔlnB = +0.574 at
place 2, −0.595 at place 4; Δbeta = +0.268 at place 3). The second
derivatives at FLOW_REF (h = 0.05, same procedure) read
∂²G2/∂lnB² = −3.325 at place 2 and −2.351 at place 4: the reading
surface is curved where its slope is near zero, which is the
signature of the producing procedure — FLOW_REF is the output of
coordinate ascent on the conjunctive place score in `rate_wave10`,
a procedure that drives own-coordinate slopes toward zero at the
kept point. The linear price of the place-2 lnB excursion is
0.0031 × 0.574 = 0.0018; the finite excursion (place-2 lnB moved to
the twin value on reference upstream, all else held) drops the G2
place-2 reading by 0.208. The local quadratic price
½·3.325·0.574² = 0.548 overshoots the finite excursion by 2.6×,
because the agree reading exp(−MAD) saturates; both local prices
misprice a 0.57-log-unit excursion, in opposite directions. Place 0
escapes the stationarity: its sensitivities read 2.839 (lnF) and
2.449 (gamma), so its small deltas price the largest sealed load
(0.12701) while its shortfall is negative. Analogy, with its mapping
stated: slope-at-reference is the gradient at a hilltop and shortfall
is height lost walking to the twin; the mapping preserves "local
slope does not price finite travel from a stationary point"; the
breaking point is that the terrain here is four coordinates per
place with upstream coupling, not a one-dimensional hill, and the
walk's cost is read place by place on cumulative spectra.

**2. Place 3's shortfall is inherited, not own.** The swap
decomposition (hybrid = twin upstream with FLOW_REF's place k
swapped in; own_recovery = hybrid − twin; inherited = ref − hybrid;
own + inherited = shortfall exactly at every place):

| k | shortfall | own recovery | inherited | joint damage on ref upstream |
|---|-----------|--------------|-----------|------------------------------|
| 0 | −0.0166 | −0.0166 | +0.0000 | −0.0166 |
| 1 | +0.0024 | +0.0165 | −0.0141 | +0.0075 |
| 2 | +0.1828 | +0.1702 | +0.0127 | +0.1916 |
| 3 | +0.2729 | +0.0075 | +0.2654 | +0.0035 |
| 4 | +0.0961 | −0.1098 | +0.2059 | +0.1834 |

Place 3 carries the largest shortfall (0.2729) and the smallest
sealed load (0.00233) — the falsifier pattern stated in SEAL.md S5
is present for this instrument. The decomposition prices why: only
0.0075 of place 3's shortfall is recovered by swapping in FLOW_REF's
place 3; 0.2654 remains, carried in the spectrum arriving from
upstream. The carrier is place 2: its own recovery is 0.1702 of its
0.1828 shortfall, and its single-coordinate excursions on reference
upstream read lnB 0.208, gamma 0.0705, lnF 0.0044, beta 0.0012
(joint 0.1916; interaction −0.0924, so the coordinates compensate
jointly rather than adding). Place 3's own beta excursion
(0.034 → 0.302) drops its G2 reading by 0.0002 on reference upstream
and 0.0010 on twin upstream: through this G2 procedure, beta at
place 3 is priced inert on both histories — the small-signal
downstream regime the v8 diagnostic priced (RATE_WAVE_REPORT.md v8),
here read directly. What beta at place 3 buys is in the G1 final
spectrum, the v12 selection reading; this G2 instrument does not
price that purchase, and no claim about it is made here.

**3. Place 4's coordinates are compensation whose sign depends on
the arriving history.** Swapping FLOW_REF's place 4 into the twin
*lowers* the twin's G2 place-4 reading (own recovery −0.1098):
on twin upstream, moving place-4 lnB to the twin value *gains*
0.1103. On reference upstream the same coordinates damage 0.1834
(lnB excursion 0.1838, gamma −0.0004). The twin's narrow place-4
bandwidth (B 82.5 against FLOW_REF's 149.6) and gamma 0 are priced
harmful against the reference history and helpful against the
twin's own arriving spectrum — the same coordinates, opposite sign,
decided by loaded history. Place 4 partially repays the inherited
cost: shortfall falls from 0.2729 at place 3 to 0.0961 at place 4.

In pattern words, with each term tied to the readings above: the
twin reaches a similar final output (G1 0.939274 by the v12 anchor
reading; final G2 gap 0.0735 by the v12 run's printed readings)
through a different loaded history. Place 2's wide bandwidth is an
excursion whose G2 cost is paid at place 2 and then carried
downstream as altered arriving spectrum — gradient demand set by
that history, in the Useful Pattern's terms — and place 4
reconfigures against that arriving spectrum, recovering part of the
cost. The residual shelf at places 2–3 (RATE_WAVE_REPORT.md v12) is
where the excursion cost sits before place 4's partial repayment.
Displacement (variant (a), ρ = +0.8000) ranks the shelf because
coordinate distance does not vanish at stationary points; displacement
alone cannot price the sign flip at place 4 or separate own from
inherited cost at place 3, which the swap readings price directly.

## What the falsifier refuses, and what stays open

The falsifier pattern is present for the sealed instrument: the
largest shortfall (place 3) sits on the smallest sealed load, and
ρ = −0.9000. What that refuses, priced by the diagnostics above, is
the linear sensitivity instrument as the measure of compensation
load on this cut: it prices slope at a near-stationary reference,
while the shortfall is finite-excursion cost plus inherited upstream
cost, neither of which a slope at the reference reads. The
loaded-history reading of the twin is not decided by this
instrument either way: the bar stated in SEAL.md S5 is not met, so
the sealed claim stays **OPEN**, and the decomposition evidence
(own/inherited split, sign-flip compensation) is mechanism pricing
at EMPIRICAL tier, not a bar verdict.

Discriminating experiments, in order:

1. **Search-path load tracking** (the experiment named in SEAL.md S5
   for this outcome): rerun the v12 hunt logging cumulative
   parameter-path length per place in normalized coordinates
   (lnF, lnB, beta/0.35, gamma/0.7), and test whether path length
   per place ranks with shortfall and with excursion damage. Path
   length prices load as history actually traversed during the hunt,
   which neither endpoint slope nor endpoint displacement reads.
2. **Excursion-priced cumulative load** (successor instrument,
   needs its own seal before it can carry a bar): per place, joint
   excursion damage on reference upstream, accumulated through k,
   with the own/inherited decomposition reported per place. On this
   cut the cumulative excursion reading gives ρ = +0.7000 against
   shortfall — at, not over, the 0.7 line — because place 4's
   repayment breaks monotone accumulation; a successor bar must
   price repayment (signed accumulation with a repair term) rather
   than assume load only grows. That case is recorded here so the
   successor seal is written against it.

## Tiers

- Bar verdict OPEN: FORCED-on-cut — a threshold comparison
  (ρ = −0.9000 against the > 0.7 bar stated in SEAL.md S5) on
  readings recomputed through `place_scores`, anchored to the
  shipped logs by P-anchor, with the rank procedure cross-checked
  by two routes.
- Stationarity, inheritance, and sign-flip mechanisms: EMPIRICAL on
  this cut — swap, excursion, and curvature readings through
  `place_scores`, with the decomposition telescoping exactly.
- The loaded-history reading of the v12 twin as a sealed claim:
  OPEN — bar unmet, discriminating experiments named above.
- Generality beyond this target cut (other targets, harder cuts
  with more places or stronger mix): OPEN.

## Files

- `s5_rate_revisited.py` — instrument; prints every reading,
  asserts every plant, writes the two outputs below.
- `s5_results.json` — per-place deltas, sensitivities, loads (all
  variants), correlations with exact permutation counts, swap
  decomposition, excursions, curvatures, plant outcomes, executed
  counters.
- `shots/s5_load_vs_shortfall.png` — panel A sealed load bars vs
  shortfall, panel B variant (a), panel C swap decomposition.

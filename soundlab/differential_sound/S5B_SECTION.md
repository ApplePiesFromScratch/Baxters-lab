# S5B — path tracking and signed excursion load: one bar passes, one conjunct fails, claim stays OPEN

Seal: `SEAL_S5B.md`, committed at eed4fb3 before any S5B code ran
(the commit is the procedure that fixes the bars below). Instrument:
`s5b_path_tracking.py` (rerunnable from any working directory; paths
resolve from the script file). Readings: `s5b_results.json`, run log
`s5b_run.log`. Chart: `shots/s5b_path_vs_shortfall.png`.

Run history, priced honestly: the first S5B run's process died in a
service restart during the evol42 start hunt, before any S5B reading
was written. Per-start checkpointing was added to the script (the
hunt procedure is unchanged; the memoisation caches are bit-identical
to recomputation under the v12 seal's own declaration, so a resumed
start reads the values the shipped procedure produces), and the run
reported here is the complete rerun. Its wall time was 2386.5 s.

## Frame and cut

- V: the v12 twin (`rate12_twin.json`, G1 0.939274 by the
  `rate12_anchor.py` re-reading procedure) and FLOW_REF on the v10
  target cut. Normalized path coordinates (lnF, lnB, beta/0.35,
  gamma/0.7).
- G: G2 place readings through `rate_wave10.place_scores(cfg, k)[1]`.
  Shortfall_k = G2_k(FLOW_REF) − G2_k(twin). Excursion damage_k is
  the twin place k's joint cost on reference upstream. Own
  recovery_k swaps FLOW_REF's place k into the twin; inherited_k is
  the shortfall remaining after that swap; the script asserts
  own + inherited = shortfall at every place (telescoping, checked
  in the run).
- θ: any `place_scores` refusal aborts the readings; none occurred
  (executed counters from the run: 86 propagates on the Exp 2 module
  instance with refused_theta 0; the hunt's counters live on the
  `rate_wave12` module instance, where the run's cache sizes —
  355250 g1 entries — and the per-start log lines are the executed
  evidence). A Spearman reading on zero-variance input is refused by
  the declared procedure in the script.

## Anchor readings

The rerun reproduces the shipped twin exactly, read through the
`rate12_anchor.py` procedure in the script: rerun f0 and all place
floats equal the shipped config (maximum coordinate difference
0.0), re-read G1/G2/flow 0.939274/0.877677/0.863225 within 1e-6 of
the recorded values. Every start's hunted score in the rerun log
matches the shipped `rate12_run.log` printed values at the printed
cut (v11twin 0.8922, v10shape 0.9113, evol7 0.8932, evol21 0.4705,
evol42 0.8758, rand101 0.4108, rand202 0.5002; whole-G1 evolutions
0.6585/0.3767/0.6514). Per-place shortfalls recomputed through
`place_scores` match the printed place lines to 4.72e-04 and
`s5_results.json` to 0.0. The winning lineage is the v10shape start,
selected by the shipped global-best rule in the rerun.

| k | twin G2 | ref G2 | shortfall | damage (ref-up) | own recovery | inherited | L (signed cum) | C (ref-up cum) |
|---|---------|--------|-----------|-----------------|--------------|-----------|----------------|----------------|
| 0 | 0.9724 | 0.9557 | −0.0166 | −0.0166 | −0.0166 | +0.0000 | −0.0166 | −0.0166 |
| 1 | 0.9517 | 0.9541 | +0.0024 | +0.0075 | +0.0165 | −0.0141 | −0.0001 | −0.0092 |
| 2 | 0.7687 | 0.9515 | +0.1828 | +0.1916 | +0.1702 | +0.0127 | +0.1701 | +0.1825 |
| 3 | 0.6706 | 0.9435 | +0.2729 | +0.0035 | +0.0075 | +0.2654 | +0.1775 | +0.1860 |
| 4 | 0.8539 | 0.9500 | +0.0961 | +0.1834 | −0.1098 | +0.2059 | +0.0677 | +0.3693 |

## Experiment 1 — search-path load tracking

Winning-lineage path lengths (hunt + refine; refine adds
[0.818, 0.871, 0.208, 0.113, 0.047]), with the step-kind split the
logging procedure recorded:

| k | path | evolve | ascent | swap | steps (ev/asc/swap) |
|---|------|--------|--------|------|---------------------|
| 0 | 3.6338 | 0.0597 | 2.8069 | 0.7673 | 1/76/1 |
| 1 | 6.3484 | 1.0984 | 2.8969 | 2.3531 | 3/48/2 |
| 2 | 10.0778 | 0.3913 | 3.8966 | 5.7899 | 3/47/3 |
| 3 | 11.0126 | 0.8279 | 1.6866 | 8.4981 | 2/19/4 |
| 4 | 5.8543 | 0.4869 | 1.0734 | 4.2941 | 3/12/2 |

The f0 path reads 5.33e-06 over 1 accepted f0 move, reported by the
logging procedure and excluded from path_k under the seal.

Correlations (hand rank procedure in the script, cross-checked
against `scipy.stats.spearmanr` in the run; exact two-sided
permutation p by enumerating all 120 permutations, cross-checked by
the rank-difference route with equal counts asserted):

- **B-PATH-a: ρ(path, shortfall) = +0.9000** (exact p = 0.0833,
  10/120). The conjunct passes the > 0.7 bar stated in SEAL_S5B.md.
- **B-PATH-b: ρ(path, excursion damage) = +0.3000** (exact
  p = 0.6833, 82/120). The conjunct fails the > 0.7 bar stated in
  SEAL_S5B.md.
- Conjunctive score min(ρ_a, ρ_b) = +0.3000. **B-PATH verdict by the
  threshold comparison in SEAL_S5B.md, read in the run: FAIL.**

Separation readings (reported under the seal, not bar conjuncts):
ρ(path, own recovery) = +0.6000 (p = 0.3500) and ρ(path, inherited)
= +0.5000 (p = 0.4500). At place 3 the path rank is 5 of 5, the
inherited rank is 5, the shortfall rank is 5, and the own-recovery
rank is 3. Path length does not separate own cost from inherited
cost at place 3 on this cut: the slot with the largest carried
shortfall is also the slot the hunt travelled most, while place 3's
own cost priced on twin upstream is 0.0075.

## Experiment 2 — signed excursion-priced cumulative load

Signed increments inc_k = own recovery_k, accumulated L_k = Σ inc_j
(table above). Correlations by the same rank procedure:

- **B-SIGNED-a: ρ(L, shortfall) = +1.0000** (exact p = 0.0167,
  2/120). Passes the > 0.7 bar by the rank procedure in the script.
- **B-SIGNED-b: inc_4 = −0.1098 < 0 and L_4 = +0.0677 < L_3 =
  +0.1775.** Passes by the threshold comparison in the run. The signed load drops 0.1098 at place 4; the
  shortfall drops 0.1768 (0.2729 → 0.0961). The instrument prices
  the repayment's direction and 62% of its magnitude. The remaining
  0.0670 is priced by the decomposition the run printed: the
  shortfall change from place 3 to 4 is (own_4 − own_3) +
  (inherited_4 − inherited_3) = −0.1173 − 0.0595, so transmission
  of arriving damage also falls at place 4, a term L does not
  accumulate. Transmission ratios read through the decomposition:
  inherited_3/L_2 = 0.2654/0.1701 = 1.56 and inherited_4/L_3 =
  0.2059/0.1775 = 1.16 — the downstream G2 reading amplifies
  arriving signed load on this cut.
- **B-SIGNED-c: inc_3 = +0.0075 < inherited_3 = +0.2654 and L_2 =
  +0.1701 > inc_3.** Passes. The instrument attributes place 3's
  shortfall to accumulated upstream load, not to place 3's own
  increment.
- **B-SIGNED verdict by the sealed threshold comparisons: PASS**
  (all three conjuncts, each read through the procedures named
  above).

Control readings by the same procedures: the ref-upstream
cumulative C reads ρ(C, shortfall) = +0.7000 (p = 0.2333) and fails
the repayment shape (C_4 = +0.3693 > C_3 = +0.1860, because
damage_4 on reference upstream is +0.1834 while the twin place 4
gains 0.1098 on twin upstream). The zero-clipped accumulation L′
(P-repair-clip plant) reads ρ(L′, shortfall) = +0.8208 yet fails
B-SIGNED-b (L′_4 = L′_3 = 0.1941): rank association alone does not
price repayment, and the signedness is the load-bearing term for
the shape conjunct, priced by that plant in the run.

## Plants

Each plant was read through the procedures named in SEAL_S5B.md, in
the run:

- P-anchor-rerun: rerun twin equals shipped twin exactly (maximum
  coordinate difference 0.0); anchor procedure readings within 1e-6
  of recorded; printed-line diff 4.72e-04; s5 diff 0.0.
- P-anchor-ref: FLOW_REF from `rate10_run.log` (1 record parsed)
  equals `b1_cfg` exactly.
- P-zero: ref against ref reads shortfall, damage, own recovery,
  and L all zero at 5 places; the all-zero path vector is refused
  by the Spearman zero-variance rule in the script.
- P-path-shuffle: π = (1, 3, 0, 4, 2) gives ρ(path′, shortfall) =
  −0.6000 and ρ(path′, damage) = −0.2000; the conjunctive B-PATH
  verdict flips to fail under the plant.
- P-sign: ρ(path, −shortfall) = −0.9000 and ρ(L, −shortfall) =
  −1.0000, exact sign flips by the rank procedure.
- P-repair-clip: clipped increments flip B-SIGNED-b to fail (above).
- Two-route Spearman: hand and scipy readings agree within 1e-9 on
  every bar input in the run; permutation counts agree across the
  two enumeration routes in the script.

## Mechanism, priced

**Why B-PATH-b fails while B-PATH-a passes.** The failure is
carried by two places, priced by the rank tables the run printed.
Place 3 holds the largest path length (11.0126, rank 5) and the
second-smallest excursion damage (0.0035, rank 2). Its path is
swap-dominated: 8.4981 of 11.0126 arrived through 4 kept swaps, so
slot 3 repeatedly received other slots' parameter blocks during the
hunt. Place 4 reads the mirror pattern: path rank 2 (5.8543)
against damage rank 4 (0.1834). Slot path length prices how much
the incumbent slot vector travelled, including swap transits;
excursion damage prices what the final coordinates cost on a clean
reference history. Those are different histories, and on this cut
they rank differently. Analogy, with its mapping stated: path
length is an odometer on the slot and excursion damage is a toll
priced on an empty road; the mapping preserves "travel accumulated
and cost priced on a clean history need not rank together"; the
breaking point is that the hunt's travel was selected on the G1
final spectrum alone, so the odometer also counts travel that
bought G1 agreement at no G2 cost.

**What path length does price.** Path ranks with the carried
shortfall (ρ = +0.9000) and, as a post-hoc diagnostic read through
the same rank procedure on the run's numbers, with the signed
cumulative load L (ρ = +0.9000, p = 0.0833). The hunt's travel
concentrated at places 2–3, where the signed load accumulates
(L_2 = 0.1701, L_3 = 0.1775) and where the residual shelf sits.
Read through the decomposition, the hunt spent its travel where
the arriving spectrum demanded reconfiguration — compensation work
against loaded history — rather than where final coordinates cost
most on a clean history. That reading is mechanism pricing at
EMPIRICAL tier; it is not a bar verdict, and the conjunctive bar
in SEAL_S5B.md stands failed in the run's threshold comparison.

**What the signed instrument prices.** L ranks the shortfall
exactly on this cut (ρ = +1.0000), prices place 4's repayment as a
negative increment (the repair term the S5 case demanded), and
attributes place 3's shortfall to upstream accumulation. Its
priced limit is transmission: L accumulates own costs priced on
twin upstream, while the shortfall also moves when downstream
places amplify or damp arriving damage (ratios 1.56 and 1.16
above). A successor-of-the-successor could price transmission
explicitly; on this cut the rank reading survives without it.

## Verdict and what stays open

- B-SIGNED: PASS — FORCED-on-cut as a threshold verdict (sealed
  conjuncts read through the named procedures, anchored to the
  shipped logs, rank procedure cross-checked by two routes in the
  run).
- B-PATH: FAIL — FORCED-on-cut as a threshold verdict (conjunctive
  min ρ = +0.3000 against the > 0.7 bar in SEAL_S5B.md). The
  falsifier pattern is present for the damage conjunct: the
  largest path length (place 3) sits on near-zero excursion
  damage.
- The loaded-history claim: **OPEN** under the verdict rule stated
  in SEAL_S5B.md before the run (SUPPORTED-on-cut required both
  bars). The signed excursion instrument carries its bar; the
  search-path instrument ranks with carried cost but not with
  clean-history excursion cost. Either reading alone would have
  mispriced the other.
- Generality beyond this target cut: OPEN.

Next discriminating step, named by the failing conjunct
(B-PATH-b): block-lineage path tracking under a new seal — follow
parameter blocks through swaps instead of slots, so swap transits
stop counting as slot travel, and test whether lineage path length
ranks with excursion damage where slot path length did not. A
cost-weighted variant (each accepted step weighted by its
excursion price) is the second named candidate. Either needs its
own seal before it can carry a bar.

## Files

- `SEAL_S5B.md` — seal, committed eed4fb3 before the run.
- `s5b_path_tracking.py` — instrument; prints every reading,
  asserts the telescoping identity and two-route counts, writes
  the outputs below.
- `s5b_results.json` — per-place readings, path tables by kind,
  correlations with exact permutation counts, bar verdicts, plant
  outcomes, executed counters, cache sizes.
- `s5b_run.log` — full run log (2386.5 s wall).
- `shots/s5b_path_vs_shortfall.png` — panel A path vs shortfall,
  panel B signed accumulation with the place-4 repair increment,
  panel C path vs excursion damage.

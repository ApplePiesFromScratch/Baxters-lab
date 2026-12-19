# Differential Sound S5B — SEAL (written and committed before any S5B code runs, 2026-12-17)

S5 (SEAL.md S5, result in S5_SECTION.md): the sealed linear
sensitivity instrument read Spearman ρ = −0.9000 against the > 0.7
bar, so the loaded-history reading of the RATE v12 shape-fit twin
stayed OPEN. S5_SECTION.md named two discriminating experiments in
order, and recorded the case the successor seal must be written
against: place 4's repayment (G2 shortfall falls from 0.2729 at
place 3 to 0.0961 at place 4) breaks monotone accumulation, so a
successor bar must price repayment with signed accumulation and a
repair term rather than assume load only grows. This seal is
written against that recorded case, before either experiment runs.

## Frame

- V: two configs on the v10 target cut — the shipped v12 shape-fit
  twin (`soundlab/rate12_twin.json`, G1 0.939274 by the
  `rate12_anchor.py` re-reading procedure) and FLOW_REF (the v10
  flow-evolved config, `rate10_run.log` "FLOW full precision" line,
  identical to `rate12_twin.json`'s `b1_cfg`). Per-place
  coordinates (F, B, g = 1.0 gauge, beta, gamma). Normalized
  coordinates for path length: x = (lnF, lnB, beta/0.35,
  gamma/0.7), the v12 hunt's own normalized block coordinates
  extended with lnF. The hunt lineage space: the v12 hunt
  procedure in `soundlab/rate_wave12.py` — sentinel, FLOW_REF
  anchor re-read, whole-G1 evolutions (seeds 7/21/42), seven
  starts (v11twin, v10shape, evol7, evol21, evol42, rand101,
  rand202) each through `hunt_v12`, global best by `g1_score`,
  then `refine_v12`. Selection inside the hunt reads `g1_score`
  only, exactly as shipped. The v12 B1 fresh flow evolution, B3
  plants, twin plants, and reorder diagnostic are not rerun: they
  carry no S5B claim, and FLOW_REF enters as the anchored constant
  the shipped hunt itself used.
- G: the G2 place reading is `rate_wave10.place_scores(cfg, k)[1]`.
  Shortfall_k = G2_k(FLOW_REF) − G2_k(twin), signed. Joint
  excursion damage_k = G2_k(FLOW_REF) − G2_k(FLOW_REF with place k
  replaced by the twin's place k) — the twin place's cost priced
  on reference upstream. Own recovery_k = G2_k(twin with place k
  replaced by FLOW_REF's place k) − G2_k(twin); inherited_k =
  G2_k(FLOW_REF) − G2_k(twin with place k replaced by FLOW_REF's
  place k); own + inherited = shortfall exactly (telescoping
  identity, asserted in code).
- θ: any `place_scores` refusal (−1, −1) aborts the S5B readings;
  inside the hunt, `g1_score` refusal scores −1 exactly as shipped
  v12 handles it. A Spearman reading on a zero-variance input is
  refused (declared), never read as 0 evidence. The rerun must
  reproduce the shipped twin (P-anchor-rerun below); if it
  diverges, the Exp 1 bar is refused — the path would belong to a
  different twin — the divergence is reported with its price, no
  substitute twin is used, and Exp 2 still runs on the shipped
  twin because its readings anchor independently.

## Experiment 1 — search-path load tracking

Procedure: rerun the v12 hunt with the hunt functions copied
verbatim from `rate_wave12.py` and logging hooks added at
accepted incumbent updates only. Path length per place slot k,
path_k, is the cumulative normalized Euclidean step sum of the
incumbent config's slot-k vector along the winning lineage
(global-best start's hunt, then refine):

- evolution replacement: when `hunt_v12` accepts an evolved elite
  (best score > current), add the normalized distance from the
  incumbent slot vector to the elite slot vector;
- joint ascent: each accepted pattern-search move (score
  improvement > 1e-4, the shipped acceptance rule) adds the
  normalized distance between successive incumbent slot vectors;
- kept swap: each slot of the kept pair adds the normalized
  distance between its pre-swap and post-swap slot vectors, plus
  the accepted re-ascent moves of the kept trial.

Declared scope of the path reading: path_k prices the incumbent
config's traversed history, not search effort — discarded swap
trials and population-internal moves are not incumbent steps and
are not counted. The f0 coordinate is global, not per-place: its
accepted-move path Σ|Δln f0| is reported separately and never
enters path_k. Path lengths are recorded for every start's hunt
as secondary readings; the bar reads the winning lineage only,
because shortfall and excursion damage are readings of the
shipped twin that lineage produced.

Bar B-PATH (conjunctive; the claim "path length ranks with the
twin's costs" is conjunctive across the two cost readings):

- B-PATH-a: Spearman ρ(path, shortfall) > 0.7 across the 5 places.
- B-PATH-b: Spearman ρ(path, excursion damage) > 0.7.

B-PATH passes iff both conjuncts pass; the conjunctive score is
min(ρ_a, ρ_b), reported with each conjunct's exact permutation p.
Falsifier: path length concentrated where shortfall and damage
are lowest (either ρ ≤ 0.7 refuses the conjunctive bar).

Priced separation reading (reported, not a bar conjunct):
ρ(path, own recovery) and ρ(path, inherited), plus place 3's
path rank against its own-recovery rank and inherited rank —
whether path length separates own cost from inherited cost at
place 3, where S5 priced shortfall 0.2729 as 0.0075 own +
0.2654 inherited.

## Experiment 2 — signed excursion-priced cumulative load (successor instrument)

Procedure: signed own-cost increment inc_k = own recovery_k —
the twin place k's G2 cost priced on the history that actually
arrives at k in the twin (positive: the twin place costs against
FLOW_REF's place on twin upstream; negative: the twin place
repays, a repair increment). Signed cumulative load
L_k = Σ_{j≤k} inc_j. The own/inherited decomposition is reported
per place alongside. Control reading (not a bar): ref-upstream
cumulative damage C_k = Σ_{j≤k} damage_j, the S5 diagnostic
accumulation, reported so the signed pricing can be compared
against monotone accumulation on the same cut.

Bar B-SIGNED (conjunctive; the claim "signed accumulated load
prices the shortfall, including repayment and inheritance" is
conjunctive across rank, repayment shape, and place-3
attribution):

- B-SIGNED-a: Spearman ρ(L, shortfall) > 0.7.
- B-SIGNED-b (repayment priced): inc_4 < 0 AND L_4 < L_3 — the
  signed accumulation decreases at place 4, the direction of the
  shortfall drop 0.2729 → 0.0961 priced by S5's anchor readings.
  Magnitudes are reported; equality of drops is not claimed.
- B-SIGNED-c (place-3 separation): inc_3 < inherited_3 AND
  L_2 > inc_3 — the instrument attributes place 3's shortfall
  mostly to accumulated upstream load, not to place 3's own
  increment.

B-SIGNED passes iff all three conjuncts pass. Falsifier: signed
accumulation ranks against shortfall, or place 4's increment
reads non-negative, or place 3's own increment carries its
shortfall.

## Overall S5B verdict rule

The loaded-history claim ("the v12 twin reaches similar output
through a different loaded history, and the residual shelf is
where that history's cost concentrates") reads SUPPORTED-on-cut
iff B-PATH and B-SIGNED both pass. If any conjunct fails, the
claim stays OPEN, the failing conjunct is named as the next
discriminating step, and each bar verdict stands on its own
readings. No bar moves after this seal except by a restatement
naming its case, recorded in the report.

## Plants (each must flip the reading it guards, or that reading is refused)

- P-anchor-rerun: the rerun's frozen twin equals the shipped
  twin exactly (f0 and all place floats), the `rate12_anchor.py`
  procedure re-reads G1/G2/flow within 1e-6 of the recorded
  values, and per-place shortfalls recomputed through
  `place_scores` match `rate12_run.log` printed lines within
  0.0015 (the printed 3-decimal cut) and `s5_results.json` within
  1e-6.
- P-anchor-ref: FLOW_REF parsed from `rate10_run.log` (exactly 1
  record) equals `rate12_twin.json` `b1_cfg` exactly.
- P-zero: ref against ref reads shortfall 0, damage 0, own
  recovery 0, L 0 at all 5 places; the all-zero path vector is
  refused by the Spearman procedure (zero variance), flipping
  the B-PATH reading to refused under the plant.
- P-path-shuffle: the fixed label permutation π = (1, 3, 0, 4, 2)
  applied to the winning path lengths (path'[k] = path[π[k]])
  must flip the conjunctive B-PATH verdict to fail — path lengths
  attached to the wrong places must not carry the bar.
- P-sign: Spearman(load, −shortfall) = −Spearman(load,
  shortfall) exactly, for both load = path and load = L, so the
  rank procedure is not structurally signed.
- P-repair-clip: increments clipped at zero,
  inc'_k = max(inc_k, 0), L' = Σ inc' (monotone accumulation,
  repair removed) must flip B-SIGNED-b to fail (L'_4 ≥ L'_3),
  breaking the signedness invariant the repayment conjunct reads.
  ρ(L', shortfall) is reported.
- Two-route Spearman: hand rank procedure against
  `scipy.stats.spearmanr` agree within 1e-9 on every bar input;
  exact two-sided permutation p by enumerating all 120
  permutations, cross-checked by a second route (permutation
  count through the rank-difference formula on untied inputs,
  Pearson-on-ranks where ties occur) with equal counts asserted.
- Executed counters: hunt `propagate` count > 0 and S5B reading
  counters reported; a run with zero executed readings is
  refused as vacuous.

## Tiers (declared before the run)

- Bar verdicts: FORCED-on-cut — threshold comparisons on
  readings recomputed through the named procedures, anchored to
  the shipped logs by the P-anchor plants, rank procedure
  cross-checked by two routes.
- Mechanism pricing (path separation at place 3, repayment
  magnitudes, transmission of upstream cost): EMPIRICAL on this
  cut.
- The loaded-history claim beyond this target cut (other
  targets, harder cuts): OPEN regardless of the S5B verdict.

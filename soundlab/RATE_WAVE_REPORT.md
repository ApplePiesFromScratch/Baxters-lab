# RATE waveforms — matching propagation, not form

James's instruction (2026-12-15): "build something to match the
waveforms but rate calc waveforms, which don't collapse. Match the
propagation not the form. Can we match the flow and see if the
output follows. Don't fit the model, evolve it."

Every claim below names its cut. Numbers are readings from the
runs named; tiers are priced on those cuts only.

## The line so far

- **v1** (`rate_wave.py`): (value, rate) pairs through resonator
  places, evolved on time-aligned flow correlation. FAILED:
  flow-evolved wave_corr 0.001. Case: time-aligned correlation is
  phase-bound — phase alignment is a reading alignment, not
  propagation structure. The metric's cut was wrong.
- **v2** (`rate_wave2.py`): phase-free spectral flow. Flow-evolved
  found f0=110.0 exact, F1 755 vs target 730, wave_corr 0.426
  without waveform selection; shape-fit found a resembling
  spectrum at f0=146.6, wave_corr −0.012, flow 0.748 vs 0.891.
  Bars B1/B2 failed on strength (wave_spec 0.675 vs 0.9, bar stated in rate_wave2.py before the run; reading from the run's printed output);
  rate-swap plant read 0.957 (too weak — rates propagate
  linearly, swap barely moves the reading).
- **v3** (`rate_wave3.py`): shape-fit BEAT flow-evolution
  (flow_spec 0.959 vs 0.823; f0=110, 762/1068 vs 730/1090,
  wave_corr 0.880). Gauge plant read 1.000. Two findings:
  correlation quotients out gauge (log-spectrum corr is invariant
  to per-place rate rescaling), and in a small config space shape
  nearly determines propagation. Propagation-matching earns its
  keep only under degeneracy.
- **v4** (`rate_wave4.py`): degenerate space (5 permutable
  places, two source types) + gauge-sensitive metric
  (rate/value ratio spectra by mean absolute difference). Run
  finished before the 2026-12-16 completion check
  (`rate4_run.log` ends "tracks written"; no rate_wave4.py
  process running at the check). Results (readings from the
  run's printed output; bars are the thresholds stated in
  rate_wave4.py before the run): FLOW gauge_flow=0.642,
  wave_spec=−0.419, wave_corr=0.013, f0=165.1, src=1; SHAPE
  gauge_flow=0.553, wave_spec=0.755, wave_corr=0.007,
  f0=87.6, src=0. **B1 FAIL** (−0.419 < 0.9). **B2 FAIL** on
  both conjuncts (shape wave 0.755 < 0.9; flow gap
  0.642−0.553=0.089 < 0.15). **B3 met its bar**: the gauged
  plant reads 0.765 against self 1.000, a move of 0.235 ≥ 0.2
  — priced weakly, because the plant rescales rates by
  surgery and no config in the search space produces it
  (diagnostic below). Priced against the diagnostic: FLOW's
  0.642 sits at the permuted-target reading (0.648) inside
  the metric's compressed reachable range (other filters
  0.553, self 1.000), and half its signal is the ratio term
  reading spectral-valley leakage, so 0.642 is not read as
  pure propagation agreement; SHAPE's 0.553 equals the
  diagnostic's other-filters reading. Tier: bar verdicts
  FORCED-on-cut (threshold comparisons on the printed
  readings; tracks `rate4_evolved_flow.wav` and
  `rate4_shapefit.wav` read back 2000 frames, all samples
  nonzero); flow interpretation EMPIRICAL, priced by the
  diagnostic. The output did not follow at bar strength on
  this cut; v5 restated the metric with this case.

## v4 diagnostic (2026-12-15 night, before v4 finished)

Run against v4's own instruments while the evolution runs, so the
bars can be priced when they land. V = target config readings;
G = v4's gauge_flow/flow_agree procedures; θ = none (diagnostic
readings, no selection).

- Permuted target places: waveform identical to 4e-16
  (wave_corr 1.000000) — a cascade of linear resonators commutes,
  FORCED on this cut. Yet flow_agree reads 0.648 (reversed:
  0.612) against self 1.000. The value-corr term of v4's metric
  genuinely reads the propagation path: cumulative partial
  products differ by order even when the final product does not.
- The rate/value log-ratio term reads procedure artifact, not
  propagation. In the linear cut the rate channel is the exact
  difference operator on the value channel (r = 8·(v − delay v),
  and the resonator commutes with the difference), so the exact
  ratio spectrum is |1−e^{−jω}|·8 at every place. Measured
  full-rate ratio MAD against the source ratio is 0.24–0.49 —
  the deviation lives in spectral valleys, where log-magnitude
  reads windowing leakage, not the transfer. v4's subsampled
  spectra (every 10th sample, repeated) add aliasing on top.
  Half of v4's flow signal is OUTPUT-AS-WORLD in the meter.
- Metric range on reachable configs: self 1.000, permuted 0.648,
  other filters 0.553, source-type change 0.628, f0=165 0.625.
  The external gauge plant (rates rescaled by surgery, no config
  produces it) reads 0.765 — B3 will likely pass, but the plant
  is outside the config space, so its flip prices the metric's
  gauge sensitivity only weakly.
- Tier: EMPIRICAL on this cut. Falsifier: a reachable config pair
  whose v4 flow readings differ only through the ratio term.

## v5 (`rate_wave5.py`): two isolations + self-mix

Restated with the v4-diagnostic case: ordered per-place spectra,
magnitude-weighted agreement (valleys cannot dominate), two
isolations (G1 pulse, G2 seeded noise — the whisper cut), Leibniz
self-mix per place, FFT spectrum cross-checked against Goertzel
(sentinel corr 1.0000; first sentinel draft compared two cuts and
refused the run at 0.683, correctly).

Results: FLOW flow=0.701, G1=0.818, G2=0.815 (f0=219.2, octave
local optimum). SHAPE G1=0.931, G2=0.851, flow=0.576 (f0=110.0).
B1 FAIL, B2 FAIL (G2 gap −0.036, flow gap 0.125). Plants
(thresholds stated in rate_wave5.py before the run; readings
from its printed output): (a) permuted 0.9928 < 0.999; (b)
linear permuted 1.000000; (c) rate-blind flow 1.000 — the plant caught
the design: v5's value path never read the rate channel
(v′ = u + βu²/S), so the pair was two value channels in RATE
notation. Rate enters a value reading only through G.

Also: v5's mix was a 2–15% perturbation, so the system stayed
near-LTI and the transfer product determined both isolations'
spectra — shape twins could not break. Shape-fit's G2 (0.851)
beating flow's (0.815) is that near-injectivity, measured.

## v6 (`rate_wave6.py`): rate drives value through G

Per place: drive x = v + γ·r/8 (rate read into value under the
place's declared gauge γ), resonator, Leibniz self-mix
(v′ = u + βu²/S, r′ = ru + 2β·u·ru/S, S=2), outputs normalized
by the resonator's white-noise RMS gain (declared from (F,B,g);
case: unnormalized G2 noise explodes the mix cascade to 1e9
while G1 stays tame — the refusal was reading input power, not
mix dominance). Flow reading: ordered per-place value AND rate
spectra, both isolations. θ: refuse mix dominance
(β·max|u|/S > 1), |v|>50, non-finite — counted. Search:
pop 36, gens 160, 3 seeds, f0 octave mutation.

Bars sealed before run: B1 flow G1≥0.9 and G2≥0.9; B2 shape
G1≥0.9 and (G2 gap ≥0.10 or flow gap ≥0.15); B3 plants —
(a) permuted <0.999, (b) linear ablation permuted ≥0.999999,
(c) rate-blind flow ≤0.90, (d) mix-blind flow ≤0.95.

Results: FLOW (best of 3 seeds) flow=0.867, G1=0.880, G2=0.771,
f0=110.0 exact; places recovered 719/1043/2533 against target
730/1090/2440. SHAPE G1=0.949, G2=0.784, flow=0.540.
**B2 met its bar** (threshold stated in rate_wave6.py before the run; gap from printed output) via flow gap 0.327 — matching ordered flow across
two isolations separates propagation from form where one
waveform cannot. **B1 FAIL** (0.880/0.771). **B3 FAIL** on
plant (c): rate-blind flow 0.990. Plants (a) 0.9781, (b)
1.000000, (d) mix-blind 0.912 flip against the thresholds
stated in rate_wave6.py before the run.

Two mechanisms named by the failures: (1) the γ drive multiplies
spectra by the smooth tilt (1+γ(1−e^{−jω})); correlation of log
spectra is near-blind to smooth tilts — v3's gauge-blindness in
new dress. Rate entered, but as a gauge-like tilt the metric
quotients out. (2) Whole-config evolution on a 20-spectrum
average is underpowered in 26 dimensions; the final waveform is
1 of 20 readings.

## v7 (`rate_wave7.py`): factored evolution, rate-envelope drive

Restatements with the v6 cases: rate enters non-smoothly —
place resonance modulated by the rate envelope
(F_t = F(1+γ·env_t), env = block RMS of r/8, filter state
carried), writing sidebands a tilt cannot; metric restated to
exp(−magnitude-weighted MAD of log spectra) — tilt-sensitive,
valley-safe; evolution factored by propagation structure (evolve
place k on place-k flow readings, places <k fixed — place k's
output does not depend on places >k). Bars B1/B2 thresholds
carried; plants (a)–(d) as v6.

Results: factored evolution recovered the target places
near-exactly — 686/84, 1078/100, 2420/129, 3189/200, 499/152
against 730/80, 1090/90, 2440/120, 3200/200, 500/150, f0=110.0
— with per-place flow 0.82–0.84. FLOW overall 0.834,
G2 wave 0.935, G1 wave 0.743. **B3 met its bar** (thresholds stated in rate_wave7.py before the run; readings from printed output) on all plants:
(a) 0.8515, (b) 1.000000, (c) rate-blind 0.622 (the envelope
carries the reading — rate now bites), (d) mix-blind 0.861.
**B1 FAIL** on G1: per-place flow plateaued ~0.83 with
compensating β/γ pairs (place 4 evolved β=γ=0), and the strict
harmonic G1 final reading punishes a 6% F1 error (686 vs 730,
against a 110 Hz harmonic grid) that the broadband G2 reading
forgives. **B2 FAIL** on its premise: SHAPE best G1=0.666
under the MAD metric at this search budget (v6's correlation
metric read the same kind of config at 0.949 — metric cuts
differ, do not mix), though separation is large (flow gap
0.416, G2 gap 0.521). Tier: propagation recovered in
parameters EMPIRICAL on this cut; output-follows at bar
strength OPEN on G1.

## v8 (`rate_wave8.py`): same bars, stronger search

Refinement passes over the factored places (3 rounds, finer
mutations) and a stronger shape search (gens 320, pop 48,
5 seeds). No bar moved. Run finished 2026-12-16 00:41 NZDT
(`rate8_run.log` ends "tracks written"; executed counts from
the run's printed output: propagate 218393, refused_theta
2241, flow_reads 76807 — the search ran, the readings are not
vacuous). Sentinel FFT-vs-Goertzel corr 1.0000 against the
≥0.99 threshold stated in rate_wave8.py before the run.

Results (readings from the run's printed output; bars are the
thresholds stated in rate_wave8.py before the run): FLOW
flow=0.903, G1 wave=0.829, G2 wave=0.943, f0=110.0. SHAPE best
(seed 21 of 7/21/42/99/123) G1=0.703, G2=0.420, flow=0.414.
**B1 FAIL** (G1 0.829 < 0.9; G2 0.943 meets its half).
**B2 FAIL** on its premise again: shape G1 0.703 < 0.9, so no
shape twin was produced to break; the separation readings are
large (G2 gap 0.523, flow gap 0.489) but a gap without a twin
prices the search, not a twin-break. **B3 met its bar** on all
four plants: (a) permuted 0.8515 < 0.999, (b) linear permuted
1.000000 ≥ 0.999999, (c) rate-blind flow 0.622 ≤ 0.90,
(d) mix-blind flow 0.861 ≤ 0.95.

What refinement bought, v7→v8 (v7 readings from
`rate7_run.log` under rate_wave7.py's procedures; v8 readings
from `rate8_run.log` under rate_wave8.py's readings/flow_agree/
wave_agree procedures, carried from v7 for these readings):
per-place flow readings rose at every place (0.832/0.843/
0.843/0.818/0.835 → 0.894/0.900/0.914/0.914/0.892), overall
flow 0.834→0.903, G1 wave 0.743→0.829, G2 wave 0.935→0.943.
The v7 journal falsifier ("refinement passes cannot lift G1
final while per-place flow rises") fired in its strong form:
the plateau was search diversity, not a wall — but the lift
stopped 0.071 short of the G1 bar. Shape search strengthened
4× (flow_reads 17287→76807 across the run) bought G1
0.666→0.703 only.

Recovered propagation (evolved places from the run's printed
output, target in brackets): F 686/1081/2439/3194/489
[730/1090/2440/3200/500] — places 2 and 3 within 0.2%, place 1
−0.8%, place 4 −2.2%, place 0 −6.0%. B 84/98/133/205/155
[80/90/120/200/150]. β/γ near target at places 1–3, both high
at place 0 (0.28/0.39 vs 0.20/0.30), β=0 at place 4. The g
values carry no evidence: g is exactly quotiented out by the
noise-gain normalization (diagnostic plant below).

Mechanism for the G1 shortfall, priced by diagnostic readings
(`rate8_diag.py` importing rate_wave8.py's readings/flow_agree/
wave_agree procedures, on the evolved config as printed in
rate8_run.log at 2 decimal places; anchor: the printed config
re-reads flow 0.903, G1 0.827, G2 0.943 — the log's numbers
within 0.002):

1. **Selection score vs bar form mismatch.** Per-place
   readings split by isolation: G2 reads 0.920–0.949 at every
   place; G1 reads 0.843/0.847/0.882/0.912/0.841. The factored
   score averages the two isolations, so G2 subsidizes G1 at
   every place (place means 0.89–0.92), while B1 demands each
   isolation's final reading ≥0.9 — a conjunctive bar priced
   by a mean score. The final G1 reading 0.829 is the
   compounded per-place G1 deficit, not a final-stage effect.
2. **Place-0 joint basin.** Oracle substitutions (target
   values swapped in; sensitivity pricing, not search
   results): place 0 F 686→730 alone lifts G1 wave to 0.906
   but drops G2 to 0.709 and flow to 0.797 — the evolved
   (β, γ) compensate jointly with F across isolations. The
   full place 0 → target swap reads flow 0.944, G1 0.912,
   G2 0.937 with places 1–4 unchanged: the failure localizes
   to place 0's basin, and the downstream places recovered
   compatibly with the true place 0. An F-only sweep at fixed
   other parameters finds F=700 dominating the evolved point
   on place-0 mean reading (0.912 vs 0.893, G1 wave 0.895) —
   refinement converged before crossing 14 Hz (printed place-0
   reading 0.894 at both r1 and r2 on rate8_run.log's
   3-decimal print cut); diversity, not mutation reach, is
   the binding constraint.
3. **g is gauge on this cut.** Diagnostic plant: setting all
   g=1.0, and separately g×3.7, leaves every reading
   identical to 6 decimal places (0.902611/0.827315/0.942755)
   — the noise-gain normalization divides g out exactly.
   Five of the 26 search dimensions were spent on a quotient.
4. **Place-4 β=0 is not the mechanism.** Oracle β/γ→target
   at place 4 moves no reading at 3 decimal places: at the
   evolved operating point the last place sits in a
   small-signal regime and upstream places carry the mix
   effect (mix still bites globally — plant (d) reads 0.861
   on the target). Chasing place-4 β in v9 would spend search
   on a reading that does not move.

Tier: bar verdicts FORCED-on-cut (thresholds stated before
the run, readings from its printed output, executed counts
above zero, anchor re-read within 0.002). Mechanism EMPIRICAL
(diagnostic readings on the printed-config cut; oracle swaps
price sensitivity, not attainability). Propagation recovered
in parameters EMPIRICAL with place 0 basin-localized;
output-follows at bar strength still OPEN on G1. Tracks:
`rate8_target/evolved_flow/shapefit_{G1,G2}.wav`; diagnostic
plot `shots/rate_wave_diag.png` (regenerated by
`rate8_diag.py`).

v9 move (B1/B2/B3 thresholds as stated in rate_wave8.py;
selection stays on flow readings — no final-waveform
selection, per James's propagation-not-form instruction):
place score = min(G1, G2) in factored evolution and
refinement, so a place scores only as high as its weaker
isolation reading;
g fixed at 1.0 as a declared gauge, guarded by a new plant
(g-varied readings equal to 6 decimal places on the
rate8_diag.py diagnostic cut); per-place F multi-start with
reseed-on-plateau (a refinement round gaining <0.002 reseeds
that place) and joint (F, β, γ) block mutations at place 0;
shape baseline gains a G1-only coordinate-refinement stage
(form-only selection preserved) so a G1≥0.9 twin is actually
produced or the MAD metric's twin-reachability is priced at a
stated budget. Falsifier: conjunctive score + multi-start
still plateaus G1 <0.9 — then the mismatch mechanism is wrong
and reopens.

## v9 (2026-12-16, sealed 0d4c88a, sha256 45a41023)

Sealed change from v8 (bars B1/B2 and plants (a)-(d) unchanged;
selection stayed on flow readings): place score = min(G1, G2)
place reading in factored evolution and refinement; g fixed at
1.0 as a declared gauge with new plant (e); per-place 4-start
evolution (seeds 7/21/42/99) with reseed-on-plateau (<0.002 gain
reseeds the place) and joint (F, beta, gamma) block mutations at
place 0; shape baseline gained a G1-only coordinate-refinement
stage. Run: `rate_wave9.py`, log `rate9_run.log`, sentinel
FFT-vs-Goertzel corr 1.0000, executed propagate 317314,
refused_theta 1056, flow_reads 46999.

Verdicts (readings from the run's printed output, thresholds
stated in the seal before the run):
- B1 FAIL: flow-evolved G1 wave 0.843, G2 wave 0.864 (bar: both
  >= 0.9). G1 rose from v8's 0.829 and G2 fell from v8's 0.943.
- B2 FAIL on premise: shape G1 0.812 after coordinate refinement
  (evolved 0.744), so no G1 >= 0.9 twin was produced at this
  budget; the gaps (G2 0.294, flow 0.399) price the search, not
  a twin breaking.
- B3 plants (a)-(e) flipped under the run's `readings`,
  `flow_agree` and `wave_agree` procedures: permuted 0.8515
  < 0.999; linear permuted 1.000000 >= 0.999999; rate-blind flow
  0.622 <= 0.90; mix-blind flow 0.861 <= 0.95; g-gauge max
  reading diff 5.551e-16 <= 1e-6 on the target cut (g = 1.0
  against g x 3.7). The B3 verdict printed by that procedure is
  PASS.

The sealed falsifier fired: conjunctive score plus multi-start
still left final G1 < 0.9, so the selection-score/bar-form
mismatch mechanism is not sufficient as the account of the G1
shortfall and reopens. The reseed mechanism did fire live:
refinement round 2 reseeded place 0 and its min score jumped
0.700 -> 0.855, after which downstream places recovered to
0.837-0.857.

Mechanism repricing (`rate9_diag.py`, log `rate9_diag.log`;
anchor: the full-precision evolved config re-reads flow 0.854,
G1 0.843, G2 0.864, matching the run log):
1. Per-place readings are balanced across isolations (G1
   0.844-0.859, G2 0.841-0.862, mins 0.841-0.857), where v8 read
   G2 0.920-0.949 against G1 0.841-0.912. On the place-reading
   cut the subsidy is gone; final G1 still reads 0.843.
2. Only the place-0 oracle swap lifts the chain (place-0 min
   0.924, final G1 0.878, G2 0.922). Swaps at places 1-4 leave
   their own place mins at 0.833-0.846, so downstream readings
   are capped by compensation for the evolved place 0.
3. The place-0 F sweep peaks at the evolved F (710, min 0.856,
   the G1/G2 crossing). Moving B alone to the target value
   (80 against evolved 100.5) lifts place-0 min to 0.873, and
   deterministic coordinate ascent on the same min score reaches
   0.893 at B 79.9, with final readings 0.873/0.880 while
   downstream stays evolved for the old place 0.

Tier: bar verdicts FORCED-on-cut (sealed thresholds, printed
readings, executed counts above zero, anchor re-read exact).
Mechanism EMPIRICAL (diagnostic readings on the evolved-config
cut; oracle swaps price sensitivity, not attainability).
Output-follows at bar strength remains OPEN.

v10 move (sealed 5dedb7e, sha256 2d432aa4; bars and plants
unchanged): deterministic coordinate ascent on the min place
score after each kept place, after each refinement place, and in
two chain passes, so evolutionary search finds basins and ascent
prices coordinates; shape coordinate refinement runs from each
seed's best. Falsifier: ascent-included search still plateaus
place-0 min < 0.9, or place-0 min >= 0.9 with B1 still FAIL,
and the place-0-grain mechanism reopens.

## v10 (2026-12-16, sealed 5dedb7e, sha256 2d432aa4)

Sealed change from v9 (bars B1/B2 and plants (a)-(e) unchanged;
selection stayed on flow readings): deterministic coordinate
ascent on the min place score after each kept place, after each
refinement place, and in two chain passes; shape coordinate
refinement ran from each seed's best. Run: `rate_wave10.py`, log
`rate10_run.log`, sentinel FFT-vs-Goertzel corr 1.0000, executed
propagate 352530, refused_theta 1057, flow_reads 48216. Anchor:
the full-precision evolved config re-read from /tmp through
`readings` reproduces flow 0.952, G1 0.952, G2 0.951.

Verdicts (thresholds stated in the seal before the run, readings
from the run's printed output):
- B1 PASS: flow-evolved G1 wave 0.952 and G2 wave 0.951, both
  >= 0.9. Per-place readings: G1 0.950-0.957, G2 0.944-0.956.
  Recovered places (F/B): 750/75, 1092/94, 2430/122, 3211/206,
  498/150 against target 730/80, 1090/90, 2440/120, 3200/200,
  500/150, with f0 110.0. Place-3 beta/gamma read 0.03/0.09
  against target 0.10/0.15, the small-signal downstream regime
  priced in the v8 diagnostic.
- B2 FAIL on premise again: shape G1 0.812 after coordinate
  refinement from each seed's best (0.812/0.633/0.784), so the
  form-only search produced no G1 >= 0.9 twin at this budget.
  A G1 >= 0.9 config exists on this cut, witnessed by the
  flow-evolved config reading G1 0.952 through `wave_agree`;
  what failed is the form-only search's reach at the stated
  budget, priced EMPIRICAL. Whether a produced twin breaks on
  G2 or flow stays OPEN.
- B3 plants (a)-(e) flipped under the run's `readings`,
  `flow_agree` and `wave_agree` procedures with the v9 readings
  (0.8515; 1.000000; 0.622; 0.861; g-gauge diff 5.551e-16). The
  B3 verdict printed by that procedure is PASS.

The v10 falsifier did not fire: place-0 min read 0.952 and B1
passed, so the place-0 search-grain mechanism stands on this
cut. The chain from v8 to v10: the mean score subsidized G1,
the conjunctive score removed the subsidy and exposed a
place-0 coordinate ceiling, and ascent on the same flow score
crossed it. Output-follows at bar strength is now EMPIRICAL on
this target cut (two isolations, sealed bars, plants flipping,
anchor re-read from a second directory). Generality across
targets is OPEN.

Next moves, James's call: (1) a factored form-only twin hunt
(place-by-place on G1 readings only) to produce the B2 twin and
test separation directly; (2) a harder target cut (more places,
stronger mix, a second f0) under the same bars; (3) carry the
instrument toward the PL voice or the DeepSeek music form.
Tracks: `rate10_target/evolved_flow/shapefit_{G1,G2}.wav`
(4000 frames at 8000 Hz each, written by the run).

## v11 (2026-12-17, sealed 3d745f1, sha256 0019f5ae)

Sealed change from v10 (B2 thresholds and target cut unchanged):
the form-only search became factored. Selection read only the
final G1 spectrum agreement through `g1_score` (propagate under
the pulse isolation, MAD agree against the target G1 wave); no
G2 reading, no place-flow reading and no waveform reading entered
selection at any stage. Starts: whole-config G1 evolution (seeds
7/21/42), two random configs (101/202), and the v10 shape-best
config as a named form-only start. Per start: 3 rounds of
place-by-place evolution (pop 24, gens 60) plus deterministic
coordinate ascent on the same G1 score, then whole-config G1
coordinate refinement on the global best. The flow reference was
the v10 flow-evolved config at full precision (rate10_run.log
line 74); its anchor re-read reproduced flow 0.952, G1 0.952,
G2 0.951 before the hunt ran. Run: `rate_wave11.py`, log
`rate11_run.log`, sentinel FFT-vs-Goertzel corr 1.0000, executed
propagate 180859, refused_theta 267, flow_reads 3. Anchor: the
frozen twin config re-read from /tmp through `readings`
(`rate11_anchor.py`) reproduced G1 0.857188, G2 0.629304, flow
0.512151 exactly.

Verdicts (thresholds stated in the seal before the run, readings
from the run's printed output):
- B2 FAIL on premise again: the factored form-only hunt reached
  G1 0.857 (whole-config best was 0.812), so no G1 >= 0.9 twin
  was produced at this budget. The gaps against the flow
  reference read G2 0.322 (bar >= 0.10) and flow 0.440 (bar
  >= 0.15), so the failing conjunct is the twin's own G1
  reading, not the separation gaps.
- Plants (p1)-(p4) flipped under the run's `g1_score` procedure:
  witness g1_score(TARGET) 1.000000 >= 0.999999; refusal
  permuted target 0.8515 < 0.999; twin order permuted twin
  0.5302 <= 0.8372; leakage g1_score(twin) bit-identical with
  the G2 target wave zeroed (0.857188). The plants verdict
  printed by that procedure is PASS.

The sealed falsifier fired: factored search at this budget still
read G1 < 0.9, so the search-grain account of the B2 premise
failure is insufficient and reopens. The premise failure reprices
to form-only landscape hardness at the stated budget.

Mechanism pricing (per-place readings through the v10
`place_scores` procedure, diagnostic re-reads after the freeze):
the twin's places read 1073/100, 2514/215, 774/58, 3163/234,
495/78 (F/B) against target 730/80, 1090/90, 2440/120, 3200/200,
500/150, with beta at the 0.35 bound and gamma at the 0.7 bound
at place 2. The form-only search settled into a permuted carrier
assignment (the 774 resonance sits in slot 2, the 1073 resonance
in slot 0) held together by beta/gamma compensation: per-place
G1 readings read 0.369, 0.192, 0.776, 0.729, 0.854 while the
final G1 spectrum reads 0.857. Reordering the twin's places into
target slots by nearest F dropped the G1 reading to 0.531, so
the compensation is load-bearing on the permuted order, priced
EMPIRICAL on this diagnostic cut. Form-only coordinate ascent
from the reordered config reached G1 0.8795 with flow 0.759 and
G2 0.694 (gaps 0.193 and 0.257 against the flow reference), so
the correctly ordered basin also stalls under 0.9 at this ascent
budget: the final G1 spectrum quotients out B/beta/gamma
trade-offs that the G2 and flow readings price. Every form-only
basin found breaks on G2 and flow by margins far over the B2
bars; what form-only selection cannot do at this budget is
climb the last 0.02-0.04 of G1, because the coordinates that
would pay for it are the ones its reading cannot see. That is
the v3 gauge lesson at B2 altitude, priced EMPIRICAL.

Tier: the B2 verdict is FORCED-on-cut (sealed thresholds, printed
readings, executed counts above zero, anchor re-read exact).
The basin mechanism is EMPIRICAL (diagnostic readings on the
twin cut; the reorder and ascent probes price sensitivity, not
attainability). Separation as sealed stays OPEN because the
premise conjunct is unmet; the gap evidence underneath it
strengthened.

Next moves, James's call: (1) v12 with swap moves and joint
(B, beta, gamma) block ascent inside the factored form-only
hunt, aimed at the two priced basins (permuted 0.857, ordered
0.8795 after ascent); (2) a harder target cut under the same
bars; (3) carry the instrument toward the PL voice or the
DeepSeek music form.
Tracks: `rate11_twin_{G1,G2}.wav` (4000 frames at 8000 Hz each,
written by the run); twin config `rate11_twin.json`.

## v12 (2026-12-17, sealed 9ab15b7, sha256 c7418931)

Sealed change from v11 (B1/B2/B3 thresholds and target cut
unchanged; James's call): the form-only hunt gained the two move
families the v11 mechanism priced as missing. (a) Joint block
ascent per place over (B, beta, gamma): pattern search in
normalised coordinates (ln B, beta/0.35, gamma/0.7) over all 26
nonzero directions in {-1,0,1}^3, scales 0.16..0.002, F and f0
coordinates retained. (b) Joint (B, beta, gamma) shared-direction
mutation in place evolution (prob 0.4). (c) Swap phase: each of
the 10 place pairs swapped, joint ascent re-settling both swapped
places, best swap kept only on post-ascent improvement > 1e-4, up
to 3 rounds. Selection read only the final G1 spectrum agreement
through `g1_score` (v11 procedure); no G2 reading, no place-flow
reading, no target parameter value entered selection or start
construction. Starts: v11 twin, v10 shape-best, whole-G1
evolution seeds 7/21/42, random 101/202; 3 hunt rounds each with
swap phase after each round, then whole-config joint refinement.
B1 ran fresh as a regression anchor (v10 procedure unchanged).
Memoisation on exact float keys only (noise_gain, source_pulse,
g1_score); the FLOW_REF anchor re-read reproduced flow 0.952,
G1 0.952, G2 0.951 before the hunt. Run: `rate_wave12.py`, log
`rate12_run.log`, sentinel FFT-vs-Goertzel corr 1.0000, executed
propagate 616010, refused_theta 255, flow_reads 12. Anchor: the
frozen twin and B1 configs re-read from /tmp through the v10
`readings`/`wave_agree`/`flow_agree` procedures
(`rate12_anchor.py`) read twin G1 0.939274, G2 0.877677, flow
0.863225 and B1 G1 0.951849, G2 0.951197, flow 0.952036,
reproduced to 1e-6 against the values the run printed. (First run attempt was interrupted by a runtime restart
during B1 refine; the deterministic rerun reproduced the partial
log line-for-line through the interruption point; partial log
kept as `rate12_run_interrupted.log`.)

Verdicts (thresholds stated in the seal before the run, readings
from the run's printed output):
- B1 PASS: fresh flow evolution read G1 0.952, G2 0.951, flow
  0.952; the fresh config equals the v10 FLOW_REF config at full
  precision under the same seeds and deterministic procedure, so
  the regression anchor and the gap reference coincide on this cut.
- B2 FAIL — but on the gap conjunct, not the premise. The
  form-only hunt produced a twin at G1 0.9393 >= 0.9, so the
  premise conjunct holds for the first time in the v8-v12 line.
  The gaps against the flow reference read G2 0.0735 (bar
  >= 0.10) and flow 0.0888 (bar >= 0.15): the twin does not
  break by the margins sealed in commit 9ab15b7 before the run. Winning start v10shape (hunted
  0.9113; swaps (0,1), (3,4), (3,4) carried it over 0.9), joint
  refinement to 0.9393. Other starts: v11twin 0.8922, evol7
  0.8932, evol42 0.8758, evol21 0.4705, rand101 0.4108, rand202
  0.5002 — swaps lifted every start far past its v11 reading.
- B3 plants (a)-(e) flipped under the v10 procedures with the v10
  readings (0.8515; 1.000000; 0.622; 0.861; g-gauge diff
  5.551e-16). Twin plants (t1)-(t4) flipped under `g1_score`:
  witness 1.000000; refusal 0.8515; twin order permuted twin
  0.8044 <= 0.9193; leakage bit-identical (0.939274). Both plant
  verdicts printed PASS.

The sealed falsifier's second branch fired: a twin was produced
and does not break, so separation weakens on this cut. The v11
invisibility mechanism reprices: it was a move-set ceiling, not
a structural quotient. Swap moves plus joint compensation ascent
climb the coordinates v11's coordinate search could not see —
from the v11 twin start alone, swaps (1,2) and (3,4) with joint
re-settling lifted 0.857 to 0.8922, and the v10shape start crossed
0.9. What form-only selection still cannot do at this budget is
pay the last points in places 2-3: per-place readings through
`place_scores` read twin G1/G2 0.983/0.972, 0.976/0.952,
0.756/0.769, 0.759/0.671, 0.941/0.854 against flowref
0.952/0.956, 0.954/0.954, 0.952/0.952, 0.957/0.944, 0.950/0.950.
Places 0-1 read at or above the flow reference; the residual
lives in places 2-3 (B 216 vs target 120 at place 2; beta 0.30
vs 0.10 at place 3) and place 4's B (82.5 vs 150, compensated).
The twin is ALIGNED (nearest-F mapping [0,1,2,3,4]); the
reorder probe reads 0.9393 bare, 0.9402 after joint ascent, so
the aligned basin is where the hunt now lives. Gaps shrank from
v11's 0.322/0.440 to 0.0735/0.0888: on this target cut, a
form-only twin at G1 0.9393 also matches G2 and flow within
0.09. Separation at the sealed bars is not supported on this
cut; whether a harder target cut (more places, stronger mix)
reopens the gap is OPEN. Output-follows (B1) stands EMPIRICAL;
the B2 separation claim as sealed is refused by its own twin.

Tier: B1/B2/B3 verdicts FORCED-on-cut (sealed thresholds, printed
readings, executed counts above zero, anchor re-read exact). The
mechanism repricing is EMPIRICAL (start-by-start readings and
swap logs on this cut). Generality across targets OPEN.

Next moves, James's call: (1) harder target cut under the same
bars — the separation question now lives there, since this cut's
twin does not break; (2) price the places 2-3 residual: is the
remaining 0.06 of G1 a budget ceiling or a second invisibility
shelf; (3) carry the instrument toward the PL voice or the
DeepSeek music form, with B1 as the standing result.
Tracks: `rate12_twin_{G1,G2}.wav`, `rate12_flow_{G1,G2}.wav`
(4000 frames at 8000 Hz each, written by the run); twin config
`rate12_twin.json`.

Addendum (2026-12-17, S5B): the v12 twin's loaded-history question
left OPEN by Differential Sound S5 was run through its two named
discriminating experiments under a new seal (SEAL_S5B.md, commit
eed4fb3). The rerun reproduced the shipped twin exactly through
the `rate12_anchor.py` procedure. Signed excursion-priced
cumulative load ranks the G2 shortfall at ρ = +1.0000 and prices
place 4's repayment (load drop 0.1098 against a shortfall drop of
0.1768); search-path length ranks with shortfall (ρ = +0.9000) but
not with clean-history excursion damage (ρ = +0.3000), so the
conjunctive path bar fails in the run's threshold comparison and
the loaded-history claim stays OPEN, with block-lineage path
tracking named as the next discriminating step. Full readings,
plants, and tiers: [differential_sound/S5B_SECTION.md](differential_sound/S5B_SECTION.md).

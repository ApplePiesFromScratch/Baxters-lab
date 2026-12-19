# SEAL — Articulation Load: does James's mouth trajectory behave as a load that precedes and prices the acoustic reading?

Sealed 2026-12-17 before any instrument code ran. This commit is the
procedure that fixes the bars below. Restate only with a named case;
never loosen a bar to pass. Base head at seal time: 9a994ab.

Charge (James, 2026-12-17): "investigate the shit out of sound...
apply the rigor at the start"; "this will be YOUR sound lab...
sciencing music out of raw mechanics". Investigation stage only —
no voice or music engine claims are made or tested here.

## Frame

- V (values allowed): the mouth-map cut of James's 59s phone video —
  `mouth.csv` aperture_norm at 30fps (frontal-gated frames only) and
  `acoustics.csv` RMS/F0 at 10ms, face segment 0–22.5s; the
  Differential Sound Medium1D (dsound.py at base head) with its
  stipulated constants (c0=0.20, lam=0.02, kd=0.05, cap=6,
  share=3/5) unchanged.
- G (maps allowed): declared resampling/interpolation between the
  30fps mouth series and the 10ms acoustic series; the declared
  onset procedure; AUC scoring; block permutation; Medium1D stepping
  under the declared drive mapping; envelope extraction; the
  declared render mapping (latch time has no intrinsic Hz — every
  Hz number below is a declared render choice, not a reading).
- θ (admission/refusal/budget): a reading is refused (no-reading,
  never agreement) when its witness count is zero or below the
  declared floor; a bar whose executed count falls below its floor
  reads THETA-vacuous, never PASS. Every check prints counts
  actually executed (onsets found, frames used, latches run,
  permutations run). The check must pass identically from the lab
  directory and from /tmp against committed files.

## The cut, named exactly

One speaker (James), one 59.0s phone video. Mouth: face segment
0–22.5s, aperture_norm from mouth.csv, frontal=1 frames only
(619 of 676 at base head; the run prints its own count). Acoustics:
RMS and F0 from acoustics.csv at 10ms over the same 0–22.5s.
Aperture is a deviation-profile proxy (mouth-map REPORT.md), error a
few pixels; it is not lip landmarks. Nothing here reads air, lungs,
or speech production in general. Generality beyond this cut: OPEN.

## Declared procedures (fixed before results)

**Onset procedure (B1).** Work on the 10ms RMS series over
0–22.5s, smoothed with a centred 30ms (3-sample) mean. Let
T_hi = 0.30 × p95(smoothed RMS over the cut) and
T_lo = 0.50 × T_hi, both computed by that formula in the run (the
formula is sealed; the numbers it produces are readings). An onset
is the first sample where smoothed RMS crosses upward through T_hi
after at least 150ms (15 samples) continuously below T_lo, with a
refractory of 300ms after each onset. Onsets are acoustic readings
produced by this procedure; they are not claimed to be phoneme
boundaries.

Restatement 1 (2026-12-17, case named; bar unchanged). The first
implementation reset the quiet counter the moment RMS entered the
[T_lo, T_hi] band, so the 150ms-below-T_lo condition could never
hold at a T_hi crossing sample: on this cut all 67 upward T_hi
crossings transit the band, and the implementation returned 0
onsets by construction — a procedure that cannot fire, not a
result. The sealed wording "crosses upward through T_hi after at
least 150ms continuously below T_lo" is restated with hysteresis
arming made explicit: the procedure arms after 15 consecutive
samples below T_lo; an onset fires at the next upward T_hi
crossing while armed (band transit is part of the rise); firing
disarms and starts the 300ms refractory; re-arming requires a
fresh 15-sample quiet run. No AUC outcome had been read when this
restatement was made (the run crashed on the empty null before
any B1 reading printed). Thresholds, windows, and bars unchanged.

**B1 predictor.** Decision times every 50ms from 1.0s to 22.0s
(printed count). Label y(t)=1 iff an onset falls in (t+200ms,
t+300ms]. Aperture feature x_ap(t) = aperture smoothed over
[t−50ms, t+50ms] minus aperture smoothed over [t−200ms, t−100ms]
— opening motion in the 200ms before t. Aperture is linearly
interpolated from frontal frames; decision times whose aperture
window contains no frontal frame within 100ms are refused and
counted. Score: AUC of x_ap against y (rank procedure, ties at
0.5). Baseline carrier x_rms(t) = smoothed RMS at t (same 30ms
smoothing), scored by the same AUC procedure against the same
labels. Null: 500 block permutations of the aperture series
(1.0s blocks, seed 20261217), x_ap recomputed per permutation,
AUC each; null p95 is the 95th percentile of that distribution.
Secondary reported reading (not a bar): AUC of aperture level at t
against voicing (F0>0) at t+250ms, same decision grid.

**B1 bars (conjunctive; both must pass; score = min over conjuncts,
no mean).**
- B1a: AUC_ap > null p95 AND AUC_ap ≥ 0.60.
- B1b: AUC_ap > AUC_rms + 0.05.
Witness floor: onsets found ≥ 8 and positive labels ≥ 8, else
B1 reads THETA-vacuous. If B1 fails, the verdict is FAIL with
mechanism pricing. No rescue: no redefined onset, no moved window,
no alternative feature promoted after the fact. A lag curve
(AUC at lags −200…+600ms in 50ms steps, label window
(t+lag, t+lag+100ms], with the shuffle null band at each lag) is
reported for pricing only; the bar reads the sealed window.

**Drive mapping (B2, priced as a choice).** Latch = 10ms of
articulation time. Aperture resampled to 100Hz by linear
interpolation over 0–22.5s (2250 latches). Drive d(i) =
A × (ap(i) − mean(ap)), A = 4.0 declared. Medium: Medium1D
n=100, probe cell 50, damp_ends=20, vent=0.05, leak=0.002 (the S1
settings of Differential Sound). Loaded twin: load_free=False.
Load-free twin: load_free=True (h frozen 0). Identical drive,
identical everything else. Envelope: the probe v is a baseband
wave following a slow drive, so its envelope is declared as |v|
smoothed with a centred 100ms (10-latch) mean; the drive envelope
is |d| smoothed the same way. Lag of a twin: argmax over
lags 0…400 latches of the Pearson correlation between drive
envelope and probe envelope shifted by that lag. Smear: total
variation of the probe envelope (sum |Δe|) divided by total
variation of the drive envelope, per twin.

**B2 bars (conjunctive).**
- B2a (lag): lag_loaded − lag_free ≥ 15 latches (150ms).
- B2b (smear): smear_loaded ≤ 0.85 × smear_free.
- B2c (load-free recovery): correlation of load-free probe
  envelope with drive envelope at lag_free ≥ 0.90, and lag_free in
  [50, 300] latches (travel-time sanity on this cut).
Witness floor: latches run = 2250 per twin and mean loaded h at
probe > 0.05 (load actually engaged), else B2 reads
THETA-vacuous (a load that never loaded decides nothing).
Output equivalence on the h=0 cut is B2c's content; totality
divergence is named: the load-free twin has no history, so it
cannot lag or smear by loading — any lag it shows is travel time
only.

**B3 plants (each must flip its reading or be priced why not).**
- P-shuffle-sample: sample-level permutation of the aperture
  drive (seed 20261217) through the loaded medium. Envelope
  structure is destroyed by construction; the plant flips iff the
  peak envelope correlation at any lag 0…400 falls below 0.30
  (no lag reading survives). If it does not flip, price why.
- P-shuffle-block: 1.0s-block permutation of the drive through
  the loaded medium. Priced, not barred: medium lag is a property
  of medium plus drive statistics; block permutation preserves
  within-block envelope statistics, so lag persistence here prices
  the mechanism (lag is medium-intrinsic, not alignment), while
  B1a is where alignment is barred. Report its lag and peak corr.
- P-rms-drive (wrong-carrier plant): RMS series over 0–22.5s as
  drive, mapped d_rms(i) = A × (rms(i) − mean(rms)) / std(rms) ×
  std(ap), same A, same medium settings, loaded. Report lag,
  smear, peak corr beside the aperture-drive readings. Priced:
  RMS is the acoustic output itself; a medium lag read on RMS
  drive prices propagation of the output, not articulation lead.
  The plant flips the interpretation iff its lag differs from the
  aperture-drive lag by ≥ 15 latches; either outcome is reported
  with numbers.
- P-ventoff: loaded twin with vent=0, leak=0. Report lag, smear,
  peak h. Priced against the vented twin (cascade is a venting
  boundary, Differential Sound S3): if venting-off does not move
  lag/smear, price why on this drive cut.

**Plants for B1 are inside B1a** (the block-shuffle null is the
plant; it must sit below the real reading for a PASS, and its
distribution is printed).

## Renders (James's ears are the deciding route for audibility)

Three wavs, same duration (22.5s), 44100Hz 16-bit PCM mono,
RMS-normalized to −15 dBFS over the full file, peaks ≤ −2 dBFS
(peak cap applied after RMS normalization; if the cap binds, the
actual RMS is reported, not hidden), 10ms raised fades. Carrier:
180Hz sine (declared mapping; latch time has no intrinsic Hz).
Amplitude follows the envelope: (1) aperture envelope directly
(aperture_norm resampled to audio rate, smoothed 30ms, mapped
[0, p99] → [0,1] clipped); (2) load-free probe envelope;
(3) loaded probe envelope. Medium envelopes keep the common time
origin (latch 0 = audio 0) so travel delay stays audible;
centring each file separately would erase the delay being
demonstrated (render hygiene lesson, Differential Sound
audio-render correction). Readback procedure on the written
files: peak dBFS, RMS dBFS, onset (first sample above −40dBFS),
spectral centroid, carrier peak frequency, share of spectral
energy above 50Hz (bar: ≥ 0.99 per file). Plots:
shots/envelopes.png (aperture, acoustic RMS, three render
envelopes on one timeline), shots/b1_lag.png (lag curve with null
band). James's listening verdict on whether the loaded render
audibly lags/smears is OPEN until he listens; no audibility claim
is tiered above the readback numbers.

## Tiers

- Instrument arithmetic (AUC procedure, lag procedure, medium
  stepping under declared constants): FORCED-on-cut as threshold
  verdicts read through the named procedures.
- Claims about James's data on this cut (B1): EMPIRICAL.
- Mechanism pricing (why a bar passed or failed): EMPIRICAL.
- Generality (other speakers, air, speech production): OPEN.
- Audibility for James: OPEN until his ears read it.

## Falsifiers, named in advance

- B1 falsifier: AUC_ap inside the block-shuffle null, or RMS-at-t
  matching/beating aperture — articulation trajectory does not
  price onset timing on this cut beyond alignment chance.
- B2 falsifier: loaded and load-free envelopes agree in lag and
  smear within margins while load is engaged (mean probe h >
  0.05) — loading does not price this drive's envelope.
- Whole-bridge falsifier: B1 passes but B2 fails (mouth leads,
  medium does not carry it), or B2 passes but B1 fails (medium
  lags any drive, mouth does not lead) — either prices the bridge
  as two separate mechanisms, not one load.

## Files this seal commits to producing

articulation.py (instrument + renders), check_articulation.py
(sealed bars, rerunnable from any directory, prints executed
counts), results.json, REPORT.md (layman's mechanisms first;
every analogy names mapping, breaking point, preserved
distinction; sentence guard run, flags restated with cases),
shots/envelopes.png, shots/b1_lag.png, three wavs. Journal entry
appended manually in BAX format; journal check PASS. Seal commit
precedes code; result commit follows. No pushes to James's repos.

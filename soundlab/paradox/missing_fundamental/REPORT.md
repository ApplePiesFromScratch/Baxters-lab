# Missing fundamental — Paradox Treasures Ep 0 instrument report

2026-12-16. Seal: `SEAL.md` committed at d8465ce before the run;
plant (b) amended with its case in a later commit, bars unchanged.

## What was built

`missing_fundamental.wav` (595350 frames re-read from disk by the
check): full 110 Hz, missing 110 Hz, then a four-note melody
(110, 130.81, 164.81, 220 Hz) built from missing harmonics {2..6},
then the four notes again with full harmonics {1..6}. Procedure:
`build_missing_fundamental.py` synthesizes 1/k-amplitude harmonics
at 44100 Hz with 20 ms raised-cosine fades and writes 16-bit WAV.
`spectrum_full_vs_missing.png` plots the DFT magnitude procedure's
output for the full and missing 110 Hz cuts; the plot was opened
and inspected, and the missing cut shows peaks at 220-660 Hz with
no peak at the marked 110 Hz line.

## Readings, procedures, tiers

- C1, no spectral component at f0 on the missing cut: tier
  FORCED-on-cut. Procedure: `check_missing_fundamental.py` re-reads
  the shipped WAV and takes the DFT magnitude at f0 over the largest
  harmonic magnitude, on four witnessed f0 values (110, 130.81,
  164.81, 220 Hz). Readings printed by the check script run:
  0.00001, 0.00002, 0.00002, 0.00002, each under the sealed 0.02
  bar (B1 PASS on 4/4 witnessed points).
- C2, the missing cut propagates with period 1/f0: tier EMPIRICAL
  on this cut. Procedure one, run by the check script: normalized
  autocorrelation at lag round(44100/f0) reads 0.9899, 0.9915,
  0.9928, 0.9939 against the sealed 0.90 bar (B2 PASS on 4/4).
  Procedure two, run by the check script: detected peak spacings
  read within 2 Hz of f0 on 16/16 witnessed spacings (B3 PASS on
  4/4).
- Plants, each run by the check script: adding the fundamental
  back flips B1 (ratio 1.6977, plant (a) PASS by the DFT
  procedure). Per-harmonic detune flips B2 (autocorrelation
  0.8426, plant (b) PASS by the autocorrelation procedure, as
  printed by the check run). The sealed plant (b) v1, a +7 Hz
  common shift, did not flip B2 (0.9549, printed by the check run);
  the case is recorded in SEAL.md, and the plant was restated
  without moving the 0.90 bar.
- C3, a listener hears pitch f0 on the missing cut: tier OPEN.
  No procedure in this lab decides C3; the deciding procedure is a
  listener reading, and James's ears are that route. Falsifier: on
  the missing segments James hears 2xf0, or no pitch, where the
  full segments read f0.

## The dissolution, priced

"Pitch" carries two readings on two cuts. On the component cut,
pitch names a spectral component present in the signal; C1 reads
that component absent. On the rate cut, pitch names the rate at
which the propagation repeats; C2 reads that rate present at 1/f0
by two procedures that share no code beyond the samples. The
paradox "hearing a note that is not there" holds only where the
component cut is taken as the definition of pitch. Where the rate
cut is named, the paradox dissolves: the signal carries the rate
without the component, and C3 decides whether a listener's reading
follows the rate cut on this material.

## Where today's threads touch, cut by cut

Three readings from 2026-12-16 share a shape without sharing a
cut. RATE v10 (soundlab cut): selection on flow readings produced
output following at G1 0.952 / G2 0.951 by the RATE_WAVE_REPORT
procedures, where form-only search produced no twin at budget.
The Ledger Ep 1 (history cut): James's older works read the unit
of account preceding coined metal, a reading priced before the
thing it later priced. Metra Ep 2 (philosophy cut): Kronecker's
frame admits only what finite construction produces, where
Cantor's frame admits the completed whole as a value. On each cut
separately, a reading or a construction precedes the thing a noun
would posit. The missing-fundamental instrument makes that shape
audible on the sound cut, subject to C3.

## OPEN

- C3 listener reading (James).
- Whether the rate reading survives wider cuts: other harmonic
  counts, noise, reverberation, phone-speaker playback. The
  phone-speaker cut is a live one: small speakers attenuate low
  fundamentals, so the missing cut and the full cut may converge
  there; that convergence is a prediction to test, not a result.
- Paradox Treasures as a series: James's call. This instrument is
  Ep 0, built so the call rests on a heard artifact, not a pitch
  for a show about pitch.

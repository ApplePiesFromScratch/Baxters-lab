# Whisper-vowel instrument — report (Paradox Treasures Ep 2)

Seal 9379311 (before any run); amendment e7d6d94 (plants restated
with cases, bars unmoved). Check re-reads the shipped WAV
(whisper_vowel.wav, 447606 frames, 10 segments; WAV kept local,
code/seal/report in git per podcast rule). Check exit 2: one bar
failed honestly. Verdicts below are the check's readings.

## Readings (from check_output.json, re-read WAV)

| segment | ac401 | acsearch | F1 | F2 | reads |
|---|---|---|---|---|---|
| voiced_a | 0.981 | 0.981 | 711 | 926 | a (0.165) |
| voiced_i | 0.981 | 0.981 | 280 | 2261 | i (0.038) |
| voiced_u | 0.981 | 0.981 | 280 | 926 | u (0.093) |
| whispered_a | -0.023 | 0.112 | 754 | 904 | a (0.189) |
| whispered_i | 0.012 | 0.170 | 215 | 2283 | i (0.226) |
| whispered_u | 0.100 | 0.258 | 280 | 904 | u (0.079) |
| plant_flat | 0.010 | 0.022 | 581 | 1335 | a (0.305) |
| plant_detune_a | -0.003 | 0.166 | 883 | 1098 | a (0.190) |
| plant_wrongvowel | 0.046 | 0.121 | 452 | 1680 | refused (0.602) |

## Bars

- B1 PASS: voiced periodicity 0.981 at the sealed lag; whispered
  -0.023..0.100; pitch-search peaks whispered 0.112-0.258 < 0.60.
- B2 FAIL (margin): same-vowel envelope correlations 0.990/0.939/
  0.993 pass the match side; margins over best cross-vowel are
  0.073 (a) and 0.066 (u) against the sealed 0.10; /i/ 0.356 PASS.
  Correlation reads the spectral bulk /a/ and /u/ share; peak
  positions carry the distinction. Bar unmoved.
- B3 PASS: classifier 3/3 voiced, 3/3 whispered; whispered/voiced
  formant ratios F1 1.061/0.769/1.000, F2 0.977/1.010/0.977, all
  inside [0.75, 1.33]. Note: /a/ F2 reads 904-926 against the 1090
  centroid in both cuts — band-peak bias toward the 900 Hz edge for
  the close F1-F2 pair; the ratio route cancels the shared bias.
- B4 PASS (restated): source-swap flips periodicity, vowel holds;
  wrong-vowel plant (450/1700) refused at 0.602 > 0.50; filter-swap
  reads /i/. Findings kept: flat noise reads /a/ (0.305) — the
  classifier reads peak positions, never prominence; prominence
  diagnostic 3.43 (whispered_a) vs 0.17 (flat) log units prices the
  missing carrier. Detune x1.45 reads /a/ via band-edge leakage.
- B5 PASS: all readings decided on the re-read 16-bit WAV.

## Claims

- C1 EMPIRICAL (B1+B5): the whispered cut carries no pitch
  periodicity on this cut, two autocorrelation routes.
- C2a EMPIRICAL (B3+B4): vowel identity survives the source swap
  P -> N, formant route.
- C2b FAIL: envelope-correlation discrimination of /a/ vs /u/ does
  not clear the sealed margin on this cut. Restated claim: identity
  is carried by peak positions, not by whole-envelope correlation.
- C3 OPEN: a listener hears the same vowels whispered. James's ears
  decide on whisper_vowel.wav (voiced a-i-u, then whispered a-i-u).
  Falsifier: a different vowel, or none, on the whispered segments.

## Dissolution

The noun "vowel" (and "voice") froze the source's reading: pitch
priced, filter pattern unpriced. Construction (N, A) inside the
system's own alphabet {P,N} x {A,I,U} enacts the negation: filter
reading present, source reading absent. Mirror of Ep 1 (rate
without component); here, resonance pattern without rate. Price
each carrier's load and the paradox becomes bookkeeping.

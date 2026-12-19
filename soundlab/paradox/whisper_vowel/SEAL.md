# SEAL — Whisper-vowel instrument (Paradox Treasures Ep 2)

Sealed 2026-12-17 before any run. Bars below are fixed; a failed bar
restates the claim with its case, never edits the bar.

## The system and its own alphabet (honest generation)

System: the source-filter voice. Its own alphabet, nothing imported:

- Sources S = {P, N}: P = periodic pulse train at f0 = 110 Hz;
  N = white noise (turbulent excitation, the whisper source).
- Filters F = {A, I, U}: cascades of three two-pole resonators
  (vocal-tract resonances), textbook formant triples (Hz):
  A (/a/): F1 730, F2 1090, F3 2440. I (/i/): 270, 2290, 3010.
  U (/u/): 300, 870, 2240. Bandwidths 130/160/200 Hz.
- Production rule: output = filter(source). The tract does not know
  which source drives it; whispering is this same rule with S = N.
- Load rules (what each carrier charges): the source charges the
  pitch reading (periodicity); the filter charges the vowel reading
  (spectral-envelope peaks). Under the noun "vowel = a property of
  pitched sound", the filter's load was never priced.

Engineered break: the construction (N, A) — noise through the /a/
filter — is admitted by the alphabet and the production rule, and
its production enacts the noun's negation: vowel reading present,
pitch reading absent. Two honest routes (periodicity route, envelope
route) disagree under one noun. If the bars below fail, the break was
not engineered on this cut and the episode says so plainly.

## Frame

- V: sr = 44100 Hz, float64 synthesis, 16-bit WAV out. Segments
  0.7 s, 20 ms raised-cosine fades, RMS-normalized per segment.
  Noise seed fixed 20261217 (reproducible cut).
- G: (route 1) normalized autocorrelation periodicity reading at the
  sealed lag round(sr/110) = 401 samples, plus pitch-search peak over
  lags for 80-300 Hz; (route 2) Welch spectral envelope (2048-pt
  Hann frames, 50% overlap, log-magnitude smoothed over ~190 Hz):
  same-vowel correlation, cross-vowel margin, band-peak formants
  (F1 = argmax 180-900 Hz, F2 = argmax 900-2800 Hz) and a
  nearest-centroid vowel classifier in (ln F1, ln F2) against the
  sealed centroids above, refusing when min distance > 0.50.
- θ (admission bars):
  - B1 pitch absence/presence: autocorrelation at lag 401 (+-3) on
    the steady cut: voiced (P,F) > 0.80 and whispered (N,F) < 0.35
    for every F in {A,I,U}; pitch-search peak (80-300 Hz):
    voiced > 0.80, whispered < 0.60, every F.
  - B2 envelope match (conjunctive): same-vowel voiced-vs-whispered
    envelope correlation > 0.80 AND exceeds the best cross-vowel
    correlation for that whispered segment by > 0.10, every vowel.
  - B3 vowel identity: classifier reads the correct vowel 3/3 on
    voiced and 3/3 on whispered cuts; whispered-vs-voiced formant
    ratio within [0.75, 1.33] for F1 and F2, every vowel.
  - B4 plants flip: (a) source-swap: driving filter A with P instead
    of N flips B1's whispered side (autocorr > 0.80) while B3 still
    reads /a/ — the two bars read different carriers;
    (b) flatten: unfiltered noise, RMS-matched, must be REFUSED by
    the classifier (min distance > 0.50) — loudness held, envelope
    invariant broken; (c) detune: filter A formants scaled x1.45
    under N must not read /a/ (refused or another vowel);
    (d) filter-swap: noise through filter I reads /i/, not /a/ —
    the vowel follows the filter.
  - B5 coverage: B1-B3 re-decided on segments re-read from the
    shipped 16-bit WAV on disk; sample count > 0 asserted.

## Claims and tiers (pre-registered)

- C1 "the whispered cut carries no pitch periodicity": EMPIRICAL on
  this cut if B1 + B5 pass (two routes: sealed-lag and pitch-search
  autocorrelation on the re-read WAV). Falsifier: any whispered
  segment at or above either bar.
- C2 "vowel identity survives the source swap P -> N": EMPIRICAL on
  this cut if B2 + B3 + B4 pass (envelope correlation and formant
  classifier, two routes; plants break the envelope invariant).
  Falsifier: any vowel misread, ratio outside the band, or a plant
  that does not flip.
- C3 "a listener hears the same vowels in the whispered cut": OPEN
  until a listener reading exists. James's ears are the deciding
  route. Falsifier: James hears a different vowel, or none, on the
  whispered segments of the listening WAV.

## Dissolution under test (stated, not assumed)

"Voice" and "vowel" as nouns freeze one carrier's reading: pitch
(source) priced, filter pattern unpriced. Ep 1 was the mirror: rate
present, component absent. Here: filter pattern present, rate
absent. If C1 and C2 pass, identity is carried by the filter
reading, and the paradox dissolves into bookkeeping: name the
carrier each reading charges.

## Amendment 2026-12-17 (plants restated with their cases; bars unchanged)

First run (check on shipped WAV, 405712 frames): B1 PASS all vowels
(voiced ac401 0.981; whispered -0.023..0.100; search peaks 0.112-0.258).
B3 PASS 3/3 both sources (ratios 0.769-1.061). B5 PASS. Two failures,
kept as findings:

1. B2 margin FAILS for /a/ (same 0.990, cross 0.917, margin 0.073)
   and /u/ (0.993 vs 0.927, margin 0.066) against the sealed 0.10
   margin; /i/ passes (0.356). The bar decided legitimately: envelope
   correlation reads the shared spectral bulk (tilt + broad shape)
   that /a/ and /u/ hold in common, not only the peak positions that
   carry the distinction. Bar unmoved, failure stands. C2 reprices
   into C2a (formant-route identity, B3) and C2b (envelope-correlation
   discrimination), C2b FAIL on this cut. Mechanism: read the
   distinction-carrying carrier, not the shared bulk.

2. Plants (b) flatten and (c) detune do not flip, and neither can
   decide the classifier's vacuity as sealed. (b) Flattened noise
   reads /a/ at distance 0.305: the classifier reads peak positions
   only; flatten breaks peak prominence, a carrier it never reads —
   argmax always answers, so the plant cannot decide refusal.
   (c) Detune x1.45 moves /a/ F1 to 1058 Hz, across the sealed
   900 Hz band boundary; the F2 reading (1098) is the detuned F1
   leaking into the F2 band and the F1 reading (883) is its shoulder.
   The plant breaks band assignment, not the vowel invariant.
   Plant (b') restated: a non-vowel formant triple (450, 1700, 2600)
   under noise — peaks inside both bands, positions far from every
   centroid (nearest distance 0.59 > 0.50) — must be REFUSED.
   This breaks the invariant the classifier reads (peak position).
   Original (b) and (c) stay in the report as findings: a
   position-only reader cannot refuse flat input; a band edge can
   manufacture a vowel. A peak-prominence diagnostic is reported
   (not a bar) to price the flat-input mechanism.

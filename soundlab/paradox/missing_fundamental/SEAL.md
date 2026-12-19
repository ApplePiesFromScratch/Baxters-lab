# SEAL — Missing fundamental instrument (Paradox Treasures Ep 0 proof)

Sealed 2026-12-16 before any run. Bars below are fixed; a failed bar
restates the claim with its case, never edits the bar.

## Frame

- V: sampled tones at sr = 44100 Hz, float64 synthesis, 16-bit WAV out.
  Candidate fundamentals f0 in {110.00, 130.81, 164.81, 220.00} Hz.
  Harmonic sets: full = {1,2,3,4,5,6} x f0; missing = {2,3,4,5,6} x f0.
  Amplitudes 1/k for harmonic k, raised-cosine fades 20 ms.
- G: (route 1) DFT magnitude spectrum (Hann window, 1 s steady cut);
  (route 2) normalized autocorrelation periodicity reading;
  (route 3) spacing/GCD reading over detected spectral peaks.
  Routes share no code beyond the synthesized samples.
- θ (admission bars):
  - B1 spectral absence: on the missing cut, DFT magnitude at f0
    < 0.02 x the largest harmonic magnitude, for every f0 in V.
  - B2 periodicity: normalized autocorrelation at lag round(sr/f0)
    > 0.90 on the missing cut, for every f0 in V.
  - B3 spacing: detected peaks on the missing cut are spaced f0
    apart (each consecutive spacing within 2 Hz of f0) and their
    GCD reading (min spacing) returns f0 within 2 Hz, every f0.
  - B4 plants flip: (a) fundamental added back -> B1 must FAIL;
    (b) harmonics shifted +7 Hz (inharmonic) -> B2 must FAIL
    (autocorrelation at the f0 lag < 0.90).
  - B5 coverage: the shipped WAV is re-read from disk (real format,
    16-bit) and B1-B3 re-decided on the re-read samples of the
    missing-fundamental segment; record count > 0 asserted.

## Claims and tiers (pre-registered)

- C1 "the missing cut carries no spectral component at f0":
  FORCED-on-cut if B1 + B5 pass (procedure: DFT on the re-read WAV).
- C2 "the missing cut still propagates with period 1/f0":
  EMPIRICAL on this cut if B2 + B3 pass (procedures: autocorrelation
  and peak spacing, two routes).
- C3 "a listener hears pitch f0 from the missing cut": OPEN until a
  listener reading exists. James's ears are the second route; no
  spectral procedure decides C3. Falsifier: James hears a different
  pitch (e.g. 2*f0) or no pitch on the missing segment.

## Falsifiers

- B1 fails if f0 magnitude >= 0.02 x max harmonic on any f0.
- B2 fails if autocorrelation at the f0 lag <= 0.90 on any f0.
- Plants: if (a) still passes B1 or (b) still passes B2, the
  corresponding check is vacuous and the claim drops to OPEN.

## Amendment 2026-12-16 (plant restated with its case; bars unchanged)

First run: B1, B2, B3, B5 PASS on all four f0; plant (a) flips;
plant (b) as sealed (+7 Hz common shift) does NOT flip B2
(autocorrelation 0.9549 > 0.90). Case that moves the plant, not the
bar: a common-mode frequency shift preserves harmonic spacing and
near-periodicity (each harmonic's phase at lag 1/f0 advances by the
same 2π·7/110 ≈ 0.40 rad, cos ≈ 0.92), so the sealed plant cannot
decide B2's vacuity — it is a translation, not a periodicity break.
Plant (b) restated: per-harmonic detune {2:+11, 3:−9, 4:+13, 5:−7,
6:+5} Hz, which destroys spacing and periodicity together. Bar
0.90 unchanged. The failed plant stays in the report as a finding:
the rate reading survives frequency translation on this cut.

## Dissolution under test (stated, not assumed)

"Pitch" as a noun freezes two readings: (i) a spectral component
present in the signal (a thing), (ii) the rate at which the
propagation repeats (a reading). The paradox "hearing a note that
is not there" needs reading (i) to be the definition. If C1 and C2
both pass, the signal carries the rate without the component, and
the paradox dissolves into a cut error: component cut vs rate cut.

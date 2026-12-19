# AV-LAB SEAL — DDCM evolved: codebook-of-propagations codec (2026-12-19)

Sealed before any build run. Hash recorded in git at seal commit.
James's charge: research DDCM, rigor it, evolve it, merge sound+video lab.

## Frame (V / G / θ)

- V (values): audio signals in R^1024, range [-1,1]; video 16 frames of
  32x32 in [0,1] (d=1024 per frame). Code: per step t a subset of M_t atoms
  from dictionary K=1024 (Hadamard basis, Rademacher diagonal from shared
  seed — H-DDCM procedure), one sign bit per atom; LS variant adds 4-bit
  quantized coefficients. Caption-analog: block means (audio 16 segments,
  video 4x4 per frame), 8-bit quantized, priced in bits.
- G (maps): medium propagation D = neighbor-diffusion mix alpha=0.25 per
  application + vent leak lambda toward caption prior. Atom injected at
  step t is propagated through D^(T-t) (loaded history: early atoms smooth,
  late atoms stay sharp — DDCM schedule in RATE terms). Video: medium state
  also carries across frames. Schedule sigma_t geometric 0.30 -> 0.02, T=16.
- θ (admission): conjunctive bars per claim below; score = minimum across
  components. A plant that does not flip refuses the claim it guards.
  Checker never edited to pass; restatement only with a named case.

## Claims and falsifiers (sealed)

- C1 ACCOUNTING (target FORCED-on-cut): codec bit counter equals exact
  integer twin sum_t [ceil(log2 C(K,M_t)) + M_t (+4 M_t if LS)] + caption
  bits, on both cuts, all rate bands. Falsifier: any mismatch by >=1 bit.
- C2 CARRIER PRICING (target FORCED-on-cut arithmetic, STIPULATED model
  sizes): with Chai's numbers (H.264 4.8 MB -> code 5116 B), charging model
  bytes M_model gives break-even N* = M_model / (4.8MB - 5116B) clips;
  exact Fraction twin agrees; ratio at N=1 with 10 GB model < 1 (the "930x"
  inverts for a single clip). Falsifier: twin disagreement or ratio >= 1.
- C3 PLANTS FLIP (target EMPIRICAL): (a) shuffled index order across steps
  drops correlation >= 0.30 on both cuts; (b) wrong seed (flipped
  Rademacher diagonal) drops >= 0.30 both cuts; (c) wrong drag alpha
  (0.25 -> 0.05 at decode) drops >= 0.10 both cuts; (d) caption removed at
  lowest band drops smoothed-correlation >= 0.20 on video cut. All plants
  stay inside declared code space. Falsifier: any plant fails to flip.
- C4 HISTORY TRANSFER (target EMPIRICAL): history-ON vs history-OFF at
  equal bits. Sealed prediction: video temporal-coherence error improves
  (frame-diff RMSE lower) with history ON. Audio PSNR direction measured,
  not sign-forced; bar = both readings reported conjunctively with C3
  plants passing. Falsifier for prediction: temporal RMSE ON >= OFF.
- C5 PERCEPTION != PIXEL (target EMPIRICAL): at lowest band, at least one
  cut shows smoothed-correlation >= 0.90 while raw PSNR <= 20 dB
  (perception-match without pixel-match; StmtPrice statement/proof analog).
  Falsifier: whenever PSNR <= 20, smoothed-corr < 0.90 on both cuts.
- C6 VENTING (target EMPIRICAL): audio transient cut, vent lambda=0.15 vs
  0 at equal bits: vented PSNR higher (Lesson-10 overshoot-vent mechanism
  transferred to audio). Falsifier: vented PSNR <= unvented.
- C7 SCHEDULE PLACEMENT (target EMPIRICAL): equal total bits placed early
  (steps 0-7) vs late (steps 8-15): early wins smoothed-correlation, late
  wins raw PSNR, on video cut. Falsifier: one placement wins both.

## Rate bands (both cuts)
LOW: M=8/step; MID: M=32/step; HIGH: M=128/step. T=16 steps.
Video encodes per frame with cross-frame medium carry (history ON) or
independent frames (OFF). Audio single 1024-sample signal, two targets:
harmonic vowel+transient, chirp.

## Verification routes
Exact twin: math.comb integers + Fraction ratios (independent of codec
counter). Second route for correlation: numpy corrcoef vs manual dot
formula. WAV readback: RMS/peak/duration/non-silent share. Frames:
contact-sheet PNG inspected visually + per-frame stats. Check script
resolves paths from its own file; must pass from av_lab/ and from /tmp.

## Word-cost (sealed)
"Compression" = transmitted indices + caption, with model/seed/medium as
named carriers priced in C2 — never the ratio alone. "930x" = H.264 bytes /
index bytes on Chai's cut, model and caption excluded; tiered as such.

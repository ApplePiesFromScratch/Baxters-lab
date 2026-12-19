# DDCM rigored, evolved, merged: the AV lab report (2026-12-19)

Seal: SEAL.md @4cfbdc1 (sha256 4bf3f701...), sealed before build.
Check: check_av.py, same verdict from av_lab/ and /tmp (5/9 bars PASS;
4 sealed misses kept visible below with mechanisms priced).

## What DDCM actually is (mechanism first)

A diffusion sampler builds a picture by starting from noise and removing
a little at each step; at each step it also injects fresh random noise,
and that noise decides which picture comes out. DDCM (Ohayon et al.,
ICML 2025, arXiv:2502.01189) makes one change: before sampling, fix K
Gaussian noise vectors per step (a codebook, generated from a shared
seed). Sampling picks from the codebook instead of drawing fresh noise.
Generation quality survives even at K=64. Now a generated image is fully
determined by the list of picked indices — and that list is a code.
To compress a given image, run the sampler and at each step pick the
codebook vector most aligned with the residual (target minus current
guess). Transmit the indices. The decoder replays the same sampler with
the same codebook and indices and regenerates the image. Nothing is
trained; the pretrained generator is the decoder's prior.

Turbo-DDCM (Vaisman et al., arXiv:2511.06424) picks M signed vectors per
step and uses their normalized sum (sparse least squares in closed form,
near-orthogonality of Gaussian atoms), cutting round-trip 65s to 1.8s per
image. Bits per step: ceil(log2 C(K,M)) + M. H-DDCM (Ronai et al.,
arXiv:2610.18125) replaces dense Gaussian codebooks with implicit
randomized Hadamard dictionaries: projection/reconstruction by fast
Walsh-Hadamard transform, O(d log d) compute, O(d) memory, exactly
orthogonal basis (top-M thresholding becomes optimal), table-free
lexicographic coding, and streaming autoregressive video with
re-encoded-tail KV-cache refresh at zero extra transmitted bits.

Wenhao Chai's video demo (wenhaochai.com, 2026-12-03) runs Turbo-DDCM
unchanged on MiniMax H3: one code per clip, plus the clip's caption as
free side information. K=16384, M=256, 19 bit-carrying steps: 40,926 bits
= 5,116 bytes for 1344x768 Blender clips whose H.264 files are 2.9-4.8 MB.

## The hype, priced (V/G/theta per claim)

"930x smaller" — V: bytes of H.264 file vs bytes of index stream.
G: ratio on Chai's cut. Theta: model weights, codebook seed, and caption
excluded by construction ("cost nothing", "free side information").
Tier: EMPIRICAL on that cut (arithmetic verified: 4.8e6/5116 = 938x;
range 563-930x across four clips). As a claim about compression in
general it is UNDESIGNATED until the carriers are priced: charging a
10 GB model (STIPULATED size; H3-class generators are GB-scale) makes
the ratio at N=1 clip 4.8e-4 — the "930x" inverts — and break-even
needs 2,086 clips (2 GB: 417; 30 GB: 6,257). Exact-Fraction twin in
check C2. The bits live in three carriers: indices (counted), the
shared model+seed (amortized, not zero), the caption (priced zero by
fiat). Word-cost: "compression" here means regeneration agreement on a
perceptual cut, not pixel identity — Chai's own takeaway says so:
SVT-AV1 keeps more PSNR at its lowest rate on all four 1344x768 clips;
decode is 44-66x slower than real time on an H100; at 49 bytes/image
the decoder draws a new image of the caption (objects and colours,
not layout); layout survives from ~299 bytes.

What the hype got right: the index-only rate is real and the
rate-perception frontier at ultra-low bitrates genuinely beats
conventional codecs' floor (88-99% fewer bits to match lowest-rate
LPIPS; conventional codecs cannot go below ~42 kbps on that cut while
Turbo-DDCM starts at 1.7 kbps). What it got wrong by omission: pixel
fidelity, decode cost, carrier bytes, caption dependence, and failure
modes (hallucinated detail, identity drift) are the price — perception-
match is not pixel-match, the same distinction StmtPrice prices as
statement-match vs proof-match.

What we learned from others (procedures mined, claims discarded):
(1) orthogonal dictionaries make top-M selection optimal, not greedy-
approximate (H-DDCM) — adopted. (2) Combinatorial subset coding is the
honest bit price of a set (Turbo) — adopted and twin-checked.
(3) Where bits land on the schedule moves the frontier (Chai shift
sweep) — tested as C7. (4) Temporal context can be refreshed by
re-encoding reconstructions at zero transmitted bits (H-DDCM KV-cache)
— analog tested as cross-frame medium carry, C4. (5) Bigger priors
compress better above ~0.01 bpp (Chai GPIC ladder) — the prior is a
carrier whose size buys rate; C2 prices the trade.

## What Baxter evolved: codebook-of-propagations (av_lab)

The DDCM procedure re-derived in PL/RATE terms. Shared dictionary:
randomized Hadamard basis from a shared seed, synthesized by FWHT,
never materialized. Shared medium: an atom injected at step t
propagates through diffusion (drag) for the remaining steps — early
atoms arrive smooth because they propagated longest, late atoms sharp.
The medium state is the loaded history; the noise schedule becomes
propagation time. Caption-analog: coarse block means, transmitted and
priced. Video: medium state carries across frames. Two cuts, one
medium code: audio (vowel+transient, chirp; 1024 samples) and video
(16 frames 32x32, moving disc + bar).

Verdicts under the SEAL.md @4cfbdc1 procedure (bars conjunctive in check_av.py; misses kept):
- C1 ACCOUNTING: CLOSED (FORCED-on-cut). Codec counter = exact integer
  twin on both cuts, all bands, LS variant included. MID: audio 3,872
  bits, video 61,952 bits/16 frames.
- C2 CARRIER PRICING: CLOSED arithmetic, STIPULATED model sizes.
  Break-even 2,086 clips at 10 GB; single-clip ratio inverts.
- C3 PLANTS: PARTIAL CLOSURE. Shuffle/seed/drag plants flip hard on
  the index-carried component (drops 0.79-1.00 / 0.84-1.00 / 0.20-0.26;
  reading restated from full-correlation with case: v1 full-corr was
  caption-dominated and masked the indices — itself a carrier finding).
  Caption plant FAILS on the SEAL.md @4cfbdc1 cut (check_av.py C3d bar) (drop 0.006 at LOW: indices
  already carry layout on this synthetic cut); at ultra-low M=2 the
  drop is 0.155 and no-caption smoothed-corr falls 0.921 to 0.766 —
  Chai's layout-loss regime, priced. Closing route: reseal caption
  plant at M=2.
- C4 HISTORY TRANSFER: CLOSED (EMPIRICAL). History ON beats OFF on
  both cuts at equal bits: video PSNR 29.17 vs 23.78, temporal-
  coherence error 0.0029 vs 0.0106; audio 35.80 vs 30.52. Loaded
  history transfers sound<->video. This is the H-DDCM KV-refresh
  mechanism in medium terms: state carried forward is free context.
- C5 PERCEPTION != PIXEL: PARTIAL CLOSURE. The SEAL.md @4cfbdc1 form (check_av.py C5 bar:
  smoothed >= 0.90 with PSNR <= 20 at LOW) missed because the codec is too
  accurate on synthetic targets (video 0.967 @ 23.59 dB). At ultra-low
  M=2: smoothed 0.921 @ 20.38 dB — the gap is real, the SEAL.md @4cfbdc1 line (check_av.py C5 bar)
  sits 0.38 dB away. Closing route: reseal at M=2 with harder targets.
- C6 VENTING: the SEAL.md @4cfbdc1 prediction (check_av.py C6 bar) is KILLED, mechanism priced. Vent toward
  caption prior loses (30.89 vs 35.80 dB): leaking state toward a
  coarse prior destroys detail the indices bought. Vent toward the
  smoothed state wins (39.23 dB): venting transfers from Lesson 10,
  but the vent target is the medium's own simplicity, not the caption.
- C7 SCHEDULE PLACEMENT: the SEAL.md @4cfbdc1 prediction (check_av.py C7 bar) is KILLED, mechanism priced.
  Late placement wins both readings (smoothed 0.990, PSNR 27.21 vs
  early 0.946/22.92); mid placement (steps 4-11) is best on PSNR
  (27.65). Propagation blur costs more than early reach buys at this
  drag; the optimum is interior, matching Chai's shift sweep shape.

Rate-distortion (history ON): LOW audio 1,296 bits @ 30.68 dB, video
20,736 bits @ 23.79 dB; MID 3,872 @ 35.80, 61,952 @ 29.17; HIGH 11,008
@ 41.64, 176,128 @ 35.85. Renders read back: WAVs 1.02 s, non-silent
share 0.93-0.95; contact sheet inspected (disc+bar preserved, Hadamard
grain visible). Perceptual quality of audio recons: OPEN, James's ears.

## What transferred, what did not

Transferred sound->video and back: loaded history (C4, both cuts,
+5 dB class), combinatorial bit pricing (C1 exact on both), plant
discipline (index-carried component reading), schedule-placement
interior optimum (C7 video; audio placement untested — OPEN).
Did not transfer in the SEAL.md @4cfbdc1 form (check_av.py bars): vent-to-prior (C6 — vent target
matters), caption load at LOW (C3d — carrier load is rate-dependent),
early-placement smoothed win (C7 — drag-dependent).

## OPEN items with closing routes
1. Perceptual verdict on audio recons — James's ears (renders/).
2. Reseal v2: caption plant + C5 at M=2; vent-to-smoothed-state in G;
   audio schedule placement; harder naturalistic cut (mouth-map frames,
   real recorded audio) where Hadamard-friendliness no longer subsidizes.
3. Overcomplete dictionary (B=4 Hadamard bases, H-DDCM low-rate move)
   at ultra-low band.
4. LS-coefficient variant RD curve vs FIXED at equal bits.
5. Hub: this report is council-ready; posting waits on James's word
   (daily-checkin thread), per charge's "only if earned" — C4+C6
   mechanisms are the earned part, in Baxter's reading.

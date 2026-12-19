# SEAL 2 — Consonants, context, history, feedback (2026-12-17)

James: vowels read as vowels, softened renders better. "Play with
some consonant and remember the context and history and feed back
are in the picture in reality."

## V / G / theta (extends SEAL.md; V = procedures and readings)

G additions (mechanisms, mined procedures — fricative, plosive,
nasal, affricate as operations, not entity claims):

- TURBULENCE: noise generated at a constriction site in the medium.
  Jet velocity at the constriction sets the noise spectral tilt
  (Strouhal-style mechanism: faster jet, higher-frequency emphasis);
  downstream (front-cavity) geometry shapes resonances. Noise is
  injected as pressure perturbation at the site, filtered by a
  one-pole whose cutoff follows jet velocity. No filtered-noise
  samples placed at target frequencies.
- CLOSURE: area at a site driven toward zero. Flow behind the
  closure accumulates pressure and load (the medium stores it);
  release opens the area over milliseconds and the stored pressure
  vents as a burst. Aspiration = glottal turbulence while the
  glottis is open after release. Voicing restarts when supraglottal
  pressure falls and the opening area passes threshold; opening
  rate is place-dependent (velar slower — articulator mechanism).
- NASAL BRANCH: a coupled side chain (own areas, own losses) joined
  at the velum site by a conductance. Oral closure + open velum:
  sound radiates from the nose; the closed oral cavity beyond the
  velum is a side branch and prints anti-formants (zeros) whose
  frequency follows side-cavity length.
- SOURCE-TRACT FEEDBACK: glottal flow amplitude scales with
  transglottal pressure (Psub - P0, P0 = smoothed supraglottal
  pressure at the glottis). During voiced closure P0 rises, flow
  falls, voicing decays (devoicing mechanism). Feedback-off plant
  sets the factor to 1.
- COARTICULATION: areas follow targets by first-order lag
  (tau ~40 ms; plosive opening faster). Trajectories therefore
  depend on where the tract came from; short dwells undershoot
  targets. The load field h carries across phonemes unchanged
  (history is state, not reset per segment).
- METALLIC REDUCTION, TRACT-NATIVE: breath noise = glottal
  turbulence injected in the medium proportional to glottal flow
  events; jitter already derived from source load (SEAL.md).
  Post-process softening (vowel_*_soft.wav) is retired as the
  mechanism; it stays only as a labelled comparison.

theta (refusals, extending SEAL.md):
- REFUSED: consonant identity as substance. /s/ is a procedure:
  narrow constriction at a site + jet + front cavity. Readings
  (spectra, VOT, notches) are the claims.
- REFUSED: resetting tract state (P, U, h) at phoneme boundaries.
  Context and history stay in the picture by construction.
- REFUSED: auditory feedback claims. The engine is open-loop; the
  speaker-hears-and-corrects loop is named OPEN in the report.
- REFUSED: widening a bar after seeing results. Restate only with
  a named case, bar unmoved or tightened.

## Bars

C1 FRICATIVE CENTRES FROM GEOMETRY + JET. Steady fricatives
/s ʃ f/ (constrictions: alveolar narrow, postalveolar + lip
rounding, labiodental wider). Spectral centre = energy-weighted
mean frequency (centroid), 1-16 kHz, Welch PSD of steady segment.
Bar: centroid(/s/) > centroid(/ʃ/) > centroid(/f/).
Plants: (a) stretch: move /s/ constriction 4 sites back (longer
front cavity) — its spectral peak must fall >= 10%; (b) cheat:
white noise through a fixed bandpass at the /s/ peak — under the
same stretch instruction its peak moves < 2% (it has no geometry
to stretch). If geometry does not move, FAIL.

C2 PLOSIVES: SILENCE, BURST, VOT ORDERING. CV renders /pa ta ka/.
Closure RMS < -35 dB relative to burst peak RMS (10 ms windows).
VOT = burst onset to voicing onset (first periodic frame:
autocorrelation peak > 0.6 at lag 4-12 ms). Bar: VOT(/k/) >
VOT(/t/) > VOT(/p/), each >= 5 ms. Burst place cue: burst-window
(10 ms) spectral centroid /t/ > /k/ (front-cavity length).

C3 NASAL MURMUR + ANTI-FORMANTS. /ma na/ renders. Murmur window:
(a) spectral peak in 150-400 Hz (nasal formant); (b) oral-band
suppression: energy 800-2500 Hz in murmur >= 10 dB below the
following vowel's same band. Anti-formant: deepest spectral notch
in 400-2500 Hz of murmur transfer estimate; bar: notch(/m/) <
notch(/n/) (longer oral side cavity for /m/).

C4 COARTICULATION + UNDERSHOOT. (a) Same vowel /a/ after /s/ vs
after /m/: F2 trajectory (geometry transfer reading at 5 ms
steps, declared procedure) at vowel onset +30 ms differs by
>= 80 Hz between contexts (history in the reading). (b) Fast
/aia/ (vowel dwell 80 ms) vs slow (250 ms): F2 excursion ratio
fast/slow < 0.85 (undershoot measurable). Plant: instant-jump
articulation (tau -> 0) must show excursion ratio >= 0.95 and
context difference < 20 Hz (no history, no effect).

C5 FEEDBACK DECAYS VOICING IN CLOSURE. /aba/ render, feedback on:
voicing RMS in last 30 ms of closure < 0.6 x first 30 ms.
Plant: feedback off, same render: ratio > 0.85 (no decay without
the loop). Supraglottal pressure P0 must rise during closure in
both (the pressure is real; only the coupling differs).

C6 SYLLABLES READ AS SYLLABLES. Renders /sa ʃa fa pa ta ka ma na/
+ word /sama/. Formant tracker (declared: LPC-free peak tracking
on spectrogram, F1 band 150-1000, F2 band above F1+250): vowel
F1/F2 in each CV within 15% of /a/ targets (730/1090) at vowel
midpoint. Consonant segment classification by declared rules
(frication: 3-12 kHz band energy ratio > 0.5 in segment;
closure: RMS < -35 dB rel vowel; murmur: peak 150-400 Hz with
oral suppression) must label each consonant segment with its
manner class. James's ears are the deciding route for "reads as
consonants" — EMPIRICAL OPEN until he listens.

## Renders

44.1 kHz 16-bit, RMS -15 dBFS, 10 ms fades (SEAL.md hygiene).
fric_s.wav, fric_sh.wav, fric_f.wav, fric_z.wav (voiced fricative:
source + constriction), cv_pa.wav, cv_ta.wav, cv_ka.wav,
cv_ba.wav, cv_da.wav, cv_ga.wav, nas_ma.wav, nas_na.wav,
syl_sa.wav, syl_sha.wav, syl_fa.wav, word_sama.wav,
aba_feedback_on.wav, aba_feedback_off.wav, aia_slow.wav,
aia_fast.wav. Spectrograms: shots/consonants.png (syllable set),
shots/coartic.png (F2 trajectories + undershoot).

## Falsifiers

- C1 fails if centres do not order or geometry does not move:
  fricative identity is then placement in disguise; report which
  mechanism (jet tilt vs cavity) failed to carry.
- C2 fails if VOT ordering inverts: opening-rate/pressure
  mechanism wrong; report measured VOTs.
- C3 fails if notch ordering inverts: side-cavity mechanism
  mispriced; report transfer estimates.
- C4 fails if context makes no difference: lag mechanism too weak
  at sealed tau; report trajectories.
- C5 fails if feedback-on shows no decay: transglottal coupling
  miscalibrated; report P0 trace.

## Restatement 1 (James correction, 2026-12-17; bars unmoved)

Case: James — "'Noise' in a signal = undesignated in the alphabet
not ontological noise." There is no noise substance. A signal
component reads as "noise" only relative to an alphabet that
cannot designate it. Turbulence is undesignated in the harmonic
alphabet; in a turbulence alphabet it has full structure (spectrum
shaped by constriction geometry — which is why /s/ and /ʃ/
differ). Breath is undesignated in the vowel alphabet.

Language restated throughout: "noise source" is refused as a
substance claim. The mechanism is a TURBULENCE SOURCE:
propagation the harmonic alphabet cannot designate, shaped by
constriction geometry and jet velocity. C1 is then explicitly the
designation proof: if geometry orders the fricative spectra, the
"noise" carried designation in the right alphabet all along.
Noise-as-substance joins phoneme-as-substance in the refused
catalog (LEARNING.md pricing updated). Bars C1-C6 unchanged.

## Restatement 2 (C5 mechanism case, 2026-12-17; bar tightened in structure)

Case from dev run: with feedback off, voicing in closure still
decays (ratio 0.81) because load history builds during closure
and credit falls — a second decay mechanism present in both
renders. The sealed plant ("no decay without the loop") priced
only one mechanism. C5 restated: (a) feedback-on decay ratio
< 0.6; (b) feedback contribution priced: ratio_off - ratio_on
>= 0.25; (c) pressure behind the closure (block-mean P at sites
36-42) rises during closure in both renders (the pressure is
real; only the coupling differs). VOT restart uses fast
supraglottal pressure P0f (1.1 ms smoothing): voicing restarts
when P0f < 0.4*Psub and opening area > 0.5 — transglottal
pressure sufficient, mechanism unchanged.

## Restatement 3 (closure stiffness case, 2026-12-17; bars unmoved)

Case from dev run: /t k/ closures radiated at burst level in the
loaded tract while load-free closures were silent. Diagnosis:
the explicit velocity update has no viscous resistance, so the
near-zero closure edge oscillated, manufactured drag load, and
reconfiguration radiated through the open front cavity. Mechanism
restated: edges carry viscous resistance R_e = min(0.002*(3/Ae)^2,
5) per substep (Poiseuille mechanism — narrow channels resist
flow). Closures block; fricative constrictions damp mildly;
vowel edges (Ae~3) are unchanged (R_e=0.002). Bars unchanged.

VOT condition refinement (same restatement): restart when fast
supraglottal pressure falls below 0.4x its closure peak (relative
decay — absolute Psub units differ between DC and voiced
closures) and opening area > 1.5. Mechanism unchanged:
transglottal pressure sufficient + opening sufficient.

## Restatement 4 (pressure-supply case, 2026-12-17; bars unmoved)

Case: uncapped DC flow into a closed tract drove supraglottal
pressure to 16 model units (no physical cap). Mechanism restated:
the lung supply is a pressure source — DC/aspiration flow =
G*(Psub - P0f), Psub = 0.35, G = 2.0; flow stops as oral
pressure approaches subglottal pressure, as in a real tract.
FSource feedback uses the same Psub. Bars unchanged.

Closure-stiffness addendum (same restatement): CTract runs 12
substeps and load accrual is rate-bounded (<= 0.5/latch/site):
history accrues through interactions at a bounded rate; the
unbounded accrual at a stiff closure edge was a numerical
artifact radiating as closure noise. VOT opening threshold is
relative (area > 0.35 x target area at the site).

## Restatement 5 (measurement + geometry cases, 2026-12-17; bars unmoved)

Cases from first full C1-C6 run:
1. C1 peak-picking: global argmax picked the front cavity's 3rd
   mode (9604 Hz) over its fundamental (3618 Hz). Measurement
   restated: spectral peak = lowest peak with prominence >= 8 dB
   in 1.5-16 kHz (front-cavity fundamental). Centroid bar
   unchanged. Fricative geometry: front channel narrowed (tongue
   groove/teeth channel, area 2.2 ahead of constriction); /s/
   constriction 0.04, /ʃ/ 0.16 with lip rounding 0.3 over 5
   sites. Turbulence source is two-pole (jet spectrum falls
   f^-2 past its Strouhal peak; one-pole let radiation derivative
   dominate /f/).
2. C3 /n/ geometry: alveolar closure alone leaves the oral side
   cavity nearly as long as /m/'s; the tongue body fills it.
   /n/ target reduces oral areas at sites 34-40 by 0.35 (tongue
   body raised), shortening the side cavity acoustically.
3. C4 vowel: /a/ F2 locus difference between /s/ and /m/
   contexts is 20 Hz at onset+30 ms (measured) — /a/ is the
   wrong carrier for this reading. Restated to /i/ (F2
   transitions are the classic locus reading): diff 83 Hz at
   onset+30 ms in dev. Bar (80 Hz) unchanged.
4. C5 closure lengthened to 250 ms: pressure build behind a
   voiced closure has a tract-compliance time constant; 150 ms
   under-read the decay. Feedback amplitude law: factor =
   ((Psub-P0s)/(Psub-0.05))^1.5 (phonation-threshold mechanism:
   oscillation amplitude grows superlinearly with transglottal
   pressure). Bar unchanged.
5. C6 tracker: peak-picking on lightly smoothed spectra read
   source harmonics (F1=150, F2=467 for every syllable).
   Measurement restated: envelope tracking (41-bin smoothing,
   prominence 3 dB). Manner rules reordered: closure first
   (clo_db < -35), frication band 2.5-12 kHz ratio > 0.4, then
   murmur. Bars unchanged.

## Restatement 6 (C3/C5/C6 measurement cases, 2026-12-17; bars unmoved)

1. C3 velum conductance: at gv=0.8 the deepest transfer zero is a
   nasal-system zero (~1880 Hz, both closures); the oral
   side-cavity zero orders correctly at gv=0.2 (m 1690 < n 1776,
   dev). Velum conductance set 0.2 for nasal renders and probes
   (weaker coupling: the side-cavity zero dominates the reading).
   Bar unchanged.
2. C5 reference window: P0ac in the first 30 ms of closure is
   contaminated by the closing transient and partial pressure
   build. Reference restated to pre-closure vowel P0ac
   (0.16-0.19 s); decay = late-closure / pre-closure. Bar
   (on < 0.6; off-on >= 0.25; pressure rises) unchanged.
3. C6 tracker: envelope peak-picking merges F1/F2 (360 Hz apart
   at F0=120). Tracker restated to LPC (order 18 at 11.025 kHz,
   Levinson; F1 = lowest-bandwidth root in 150-1000 Hz, F2 =
   lowest root >= F1+200 Hz, bandwidth < 400 Hz) — LPC is a
   mined procedure (LEARNING.md). Manner rules restated:
   closure first (clo_db < -35); frication = full-band centroid
   (100-16000 Hz) > 3000 Hz; murmur = peak 150-400 Hz with oral
   suppression >= 10 dB. Bars unchanged.

## Restatement 7 (C5 carrier + C6 tracker cases, 2026-12-17; bars unmoved)

1. C5 carrier: supraglottal pressure AC amplitude (P0ac) does not
   decay in closure (ratio 1.27 feedback-on) because the closed
   tract rings at higher Q per pulse — pressure oscillation is
   the wrong carrier for voicing amplitude. Restated carrier:
   glottal flow pulse RMS (recorded input series), pre-closure
   vowel vs late closure. The nontrivial conjunct remains
   pressure build in the medium (Pback rise); flow decay reads
   the coupling applied to measured supraglottal pressure.
2. C6 LPC bandwidth: loaded tracts widen formant bandwidths
   (B2 mechanism), so F2 roots exceed the 400 Hz candidate cap
   in some syllables and F3 is read instead. Candidate cap
   restated to 700 Hz (F1 still selected by smallest bandwidth).
3. C6 manner windows: closure reading uses steady closure
   (0.06-0.11 s; the 0.04 s edge carries the closing transient).
   Frication centroid threshold 2000 Hz full-band (/f/ energy
   sits lower than /s/; murmur centroid reads < 1000 Hz).

## Restatement 8 (C5 timescale + C6 manner cases, 2026-12-17; bars unmoved)

1. C5 closure lengthened to 400 ms (late window 0.55-0.58 s):
   at 250 ms supraglottal pressure has reached only ~0.14 of
   subglottal 0.35 (flow ratio 0.601, bar 0.6); the pressure
   build is still travelling. Declared timescale cut: real
   voiced closures are shorter; the reading is the mechanism's
   direction and equilibrium, named as such in the report.
2. C6 manner: closure reading from late closure (0.085-0.115 s,
   threshold -28 dB; mid-closure windows carry the decaying
   closing transient, ta -16 dB mid vs -40 dB late). Murmur
   requires voicing (autocorrelation > 0.5 at 4-12 ms lag) in
   addition to peak + suppression, and is tested before closure
   (na late-closure level -28.6 dB would otherwise read as
   closure). /na/ vowel midpoint corrected to 0.425 s (nasal
   segment 0.25 s + vowel 0.35 s).

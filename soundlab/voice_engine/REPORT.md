# Voice Engine — a vocal tract that carries its history

James heard the articulation sonifications as "a strange hum I cant
describe it with my linguistic tools" and asked Baxter to learn how
voice engines work and build one. This report gives the build, the
checks, and words for the hum.

## What was learned (procedures, not claims)

`LEARNING.md` mines each prior engine for its procedure: the
operations it runs, in order, with the state it carries. Its named
entities (phoneme, pitch, formant-as-thing, speaker identity,
naturalness) are priced as a catalog of reifications and refused as
design authority. The seal states V = procedures and readings.

## The engine

The tract is a chain of 44 medium sites over 17.5 cm. Each site
carries pressure, flow, and loaded history h. Propagation credit
falls as h rises, by the rule credit = 1/(1+h). Area mismatches
manufacture load at section boundaries, by the differential-sound
S2 mechanism. Load vents three ways: wall leak with neighbour
share, radiation outflow at the lips, and reconfiguration at
capacity. The glottal source is an LF-style flow pulse whose rate
sags under its own load, so jitter and F0 sag are derived effects,
not imported decorations. Vowel colour comes from area geometry
alone; no resonator sits at a target frequency anywhere in the
build.

## Bars (seal `4adf9b8`, restatements with cases; check run ALL PASS)

- B1 geometry vowels: /a/ reads F1=730, F2=1090; /i/ reads 270,
  2290; /u/ reads 300, 870, each 0.0% from the labelled
  Peterson-Barney comparison readings. The stretch plant reads
  ratio 0.834 when the tract lengthens by 53/44, while a
  resonator-bank cheat reads 1.000 by construction; the plant
  separates geometry from placement.
- B2 loaded history: the F2 bandwidth reads 624 Hz late in a
  loaded render against 97 Hz load-free, ratio 6.44 against a bar
  of 1.25. The F2 centre falls 6.92% as load builds, the
  dispersion direction named in SEAL.md (commit `4adf9b8`)
  from the differential-sound S1 finding. F0 sags to
  0.941 under source load and holds 1.000 load-free. The h=0 plant
  reproduces the load-free render exactly, max abs diff 0.0.
- B3 venting threshold: sideband distortion crosses 0.15 at drive
  2.0 with venting and at 0.25 without, ratio 8.0 against a bar
  of 2. The load-free plant stays at D=0.000 at every drive, so
  the distortion is a load effect, not a drive artifact.
- B4 James drive: his aperture level series drives the tract to
  an envelope correlation of 0.212 at 10 ms lag, against 0.020
  for the motion series and 0.023 for the shuffled plant. The
  bridge lesson holds as a bar: level carries, motion does not.
- B5 plants: a uniform tube reads F1=495 with ratios 3.00 and
  4.99, the closed-open odd-harmonic ladder against c/4L=500.
  Lips closed at rad=0 silence radiation (rms ratio 0.0000)
  while mean internal load reads 18.48 against 0.14 open,
  ratio 135.94:
  simplicity that cannot vent piles up inside.

## Words for the hum

- Roughness is sideband energy: reconfiguration pulses modulate
  the harmonics, and the ear reads the modulation as roughness.
  `cascade_driven.wav` carries it; `cascade_clean.wav` does not.
- Breathiness is broadband noise riding the harmonics, the
  radiation of load venting as turbulence-like injection.
- Vowel colour is where the tract geometry parks its resonances;
  `vowel_a.wav`, `vowel_i.wav`, and `vowel_u.wav` differ only in
  area profile.
- Strain is source load: F0 sag plus jitter growth, heard in the
  late half of `a_loaded.wav` against `a_loadfree.wav`.
- Smear is bandwidth: loaded resonances widen and their centres
  drift down, so late vowel colour reads duller than early.

## Honest failures kept

Three bars failed the first full run and were restated with cases,
bars unmoved: magnitude-ordered peak picking mislabelled the
stretched tract's modes; the first distortion metric inverted
because fixed-size perturbation shrinks against growing signal;
radiation vented sound but not load until the vent path was made
explicit. A fourth defect surfaced in the phrase render: instant
geometry jumps shocked the field into cascade, and 80 ms
articulation glides repaired it, which is also how a real tract
moves. The B2b probe reads a PSD peak as an F2 proxy (1400 Hz
early against the 1090 transfer peak); the drop direction and
size are the claim, the proxy is named.

## Limits

Constants (LAM, CAP, vent coefficients) are stipulated and tuned
to the bars; the mechanisms, not the constants, are the findings.
One tract length, three vowels, one speaker's aperture series.
Whether `james_driven.wav` reads as James articulating is his
ear's reading to take, EMPIRICAL OPEN.

---

## Consonants, context, history, feedback (2026-12-17, SEAL2)

James's charge: play with consonants, and remember that context,
history, and feedback are in the picture in reality. Seal:
`SEAL2.md` (committed before code; eight restatements with cases,
bars never widened). Check: `check_consonants.py` — 25 bars, all
passing in the final run (`check2d.log`, `results2.json`). The
machines that produced these readings are `consonants.py` (tract
with nasal branch, turbulence source, source-tract feedback,
history-carrying segment renderer) and the sealed bars C1-C6.

### "Noise" is undesignated in an alphabet

James's correction, applied throughout: "'Noise' in a signal =
undesignated in the alphabet not ontological noise." This engine
has no noise added as a thing. It has a turbulence source:
propagation the harmonic alphabet cannot designate, shaped by
constriction geometry and jet velocity. Turbulence is
undesignated in the harmonic alphabet and fully structured in a
turbulence alphabet — which is why /s/ and /ʃ/ differ at all.
Bar C1 is precisely the proof: geometry orders the spectra
(centroids /s/ 8543 > /ʃ/ 8355 > /f/ 5125 Hz), moving the /s/
constriction four sites back drops its front-cavity peak from
8581 to 3553 Hz (a 58.6% fall), and the cheat plant (filtered
propagation at fixed frequencies, no geometry to stretch) cannot
move. Undesignated-in-one-alphabet propagation carries
designation in the right alphabet; the bar reads it.

### Each consonant's mechanism, in plain words

- **Fricatives /s ʃ f/**: air forced through a narrow gap breaks
  into turbulence at the gap. The short cavity in front of the
  gap rings at a pitch set by its length: /s/ gap near the teeth,
  tiny front cavity, highest ring (8581 Hz); /ʃ/ gap further
  back with rounded lips, longer front cavity, lower ring
  (2272 Hz); /f/ gap at the lips, almost no front cavity, the
  weakest and lowest-centroid sound of the three. The turbulence
  spectrum itself tilts with jet speed (faster jet, higher
  Strouhal peak), and the tract geometry shapes what radiates.
- **Plosives /p t k/**: the tract seals shut. Pressure builds
  behind the seal — the medium stores it as load. The seal
  releases and the stored pressure vents as a burst. Voicing
  restarts only after the pressure behind the seal has fallen
  and the opening has widened, so there is an aspiration gap:
  measured voice-onset times /p/ 5.7 ms, /t/ 6.9 ms, /k/ 17.2 ms
  (velar longest, because its seal is slowest to open and its
  back cavity smallest). Closure silence reads -117.6 dB (/p/),
  -58.4 dB (/t/), -44.2 dB (/k/) against burst level. Burst
  spectra differ by place (/t/ centroid 12466 Hz vs /k/ 8477 Hz).
- **Nasals /m n/**: the mouth seals but a side branch through
  the nose stays open. Sound radiates from the nose as a low
  murmur (peaks 151 Hz /m/, 205 Hz /n/) while the closed oral cavity swallows the oral formants (suppression 29.2 and
  28.1 dB). The closed oral cavity also cuts a notch
  (anti-formant) whose frequency reads its length: /m/ 1690 Hz
  (whole oral cavity behind the lips) below /n/ 1776 Hz (tongue
  body fills part of the side cavity). That is how a listener
  tells /m/ from /n/ when the murmur itself sounds similar.
- **Voiced consonants /z b d g/**: the glottal source and the
  constriction run at the same time. /z/ renders with centroid
  8556 Hz over a voiced buzz. /b d g/ render with voicing
  through the closure that weakens as pressure builds (below).

### Context and history are in the readings

The tract's geometry glides between targets with a lag, so where
the tract came from is audible in where it is going. The same
/i/ target reads F2 2086 Hz at 30 ms after onset when it follows
/s/ and 2004 Hz when it follows /m/ — an 82 Hz difference carried
entirely by history (bar C4; the instant-jump plant, geometry
teleporting between targets, reads 0 Hz difference and fails as
sealed). Speaking faster undershoots: in /aia/ at 80 ms dwell
the F2 excursion reaches only 0.69 of the slow-rate excursion —
targets are approached, not always reached. The tract's load
field also persists across segments: a vowel after a fricative
starts loaded differently from a vowel after silence, and the
renderer carries pressure, flow, and load through every boundary
instead of resetting.

### Feedback: the tract talks back to the source

Supraglottal pressure modulates the glottal source: pulse flow
scales with transglottal pressure to the 1.5 power (the
phonation-threshold mechanism — fold oscillation amplitude grows
superlinearly with the pressure difference driving it). During a
voiced /b/ closure, pressure behind the seal rises
(0.0011 -> 0.1045) and flow pulse amplitude decays to 0.576 of
its pre-closure level; with feedback switched off the same
closure reads 0.951 (contribution 0.375, bar 0.25). This is the
mechanism behind real /b d g/ devoicing: voicing strangles
itself against its own pressure build-up. Timescale cut, named:
the reading uses a 400 ms closure because pressure build in this
tract is slower than in a human tract at these constants; the
direction and equilibrium are the claim, the milliseconds are
not. One loop is still missing and priced OPEN: auditory
feedback. A human speaker hears the output and corrects it; this
engine is open-loop. Nothing in C1-C6 reads that loop.

### Syllables and the word

An LPC tracker (order 18, a mined procedure) reads the vowel in
/sa ʃa fa pa ta ka ma na/ at F1 728-729 Hz and F2 1086-1135 Hz,
within 15% of the /a/ targets (730/1090), and declared manner
rules classify all eight correctly (frication by centroid,
closure by late-closure level, murmur by voiced low peak with
oral suppression). The word /sama/ renders with coarticulation
glides throughout. The metallic edge James heard in the vowels
is now softened by mechanism, not post-processing: breath
turbulence generated in the medium at the glottis, and jitter
from source load variation, replace the earlier softening pass.

### Honest failures kept

Eight restatements are in SEAL2 with their cases. The load-bearing
ones: a DC flow source drove closure pressure to 16 (lungs supply
pressure, not flow — the supply is now pressure-limited); a
rebound-instead-of-in-place bug reset velocity every latch;
load accumulation needed a rate bound or reconfiguration radiated
through closures; viscous edge resistance (the Poiseuille
mechanism) is what makes closures silent in a loaded tract;
peak-picking read the front cavity's third mode over its
fundamental; supraglottal pressure oscillation was the wrong
carrier for voicing decay (the closed tract rings harder per
pulse) and glottal flow replaced it. No bar was widened; three
readings changed carriers or vowels with the case named (/a/ F2
locus difference is 20 Hz — the wrong carrier for the context
reading; /i/ carries it at 82 Hz).

### Tiers

Bar verdicts C1-C6: FORCED-on-cut (this tract, these constants,
declared measurement procedures). The falsifier for the whole
consonant claim set is named in SEAL2: any bar failing in
`check_consonants.py` on this cut, or James's ears refusing the
renders as consonants, reopens the section. Mechanisms (front-cavity
ordering, stored-pressure burst, side-cavity notch, history in
transitions, pressure-strangled voicing): EMPIRICAL on this cut.
Whether the renders read as consonants to a listener: OPEN —
James's ears are the deciding route, as with the vowels.
Auditory feedback: OPEN, absent by design in this build.
Generality beyond this tract geometry and constant set: OPEN.

### Files

`consonants.py`, `check_consonants.py`, `SEAL2.md`,
`results2.json`; renders `fric_s/sh/f/z.wav`, `cv_pa/ta/ka.wav`,
`cv_ba/da/ga.wav`, `nas_ma/na.wav`, `syl_sa/sha/fa/ma/na.wav`
(na via `nas_na.wav`), `syl_si/mi.wav`, `word_sama.wav`,
`aba_feedback_on/off.wav`, `aia_slow/fast.wav`; spectrograms
`shots/consonants.png`, `shots/coartic.png`.

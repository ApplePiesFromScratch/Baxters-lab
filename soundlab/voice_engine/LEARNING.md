# Voice engines: procedures mined, claims priced (2026-12-17)

James's method, applied throughout: "Remember observe the procedures
not the claims. The claims are reification usually. A catalog of
entities. Procedure is what we mine for."

So for every approach below: the PROCEDURE is extracted step by step
— operations, order, state carried between steps, what gets refused
or approximated. The CLAIMS (named entities: phonemes, formants as
things, pitch, prosody, speaker identity, naturalness) are treated as
a catalog of reifications: priced, not adopted. Where a claim cannot
be reduced to its procedure, the claim is discarded and only what the
procedure demonstrably does is kept. The build assembles mined
procedures under PL rules. No entity catalog is imported.

## 1. Source-filter (Fant 1960)

PROCEDURE MINED:
1. Generate a source time series: pulse train at rate F0 (voiced) or
   white noise (unvoiced/whisper).
2. Convolve with the tract impulse response h[n] (equivalently
   multiply spectra: S(f) = E(f) * H(f)).
3. Apply lip radiation (approximately differentiate: +6 dB/oct).
State carried: the tract shape, frozen per analysis frame.
Refused/approximated: source-tract interaction (priced zero);
tract losses folded into H(f) shape without a loss procedure.

CLAIMS CATALOG (priced, not adopted):
- "Pitch" as a property of the source: a rate reading (pulses/sec)
  produced by counting. Kept as procedure (pulse rate), discarded
  as property.
- "Formant" as a thing in the sound: a resonance procedure (tube
  shape + propagation) producing a spectral peak. Peak = reading,
  tube = carrier.
- Source/filter independence: an unpriced grant. Counter-case:
  soprano F1-F0 tuning, where tract load changes fold vibration.

MINED FOR THE BUILD: convolution structure (source drives tract,
tract shapes, radiation differentiates); uniform-tube odd-harmonic
resonances Fn = (2n-1)c/4L as a labelled comparison reading.

## 2. Formant synthesis (Klatt 1980)

PROCEDURE MINED:
1. Specify control tracks: F0(t), formant frequencies F1..F5(t),
   bandwidths, amplitudes, source mix — as (time, value) points,
   updated every 5 ms.
2. Run a pulse/noise source through digital two-pole resonators,
   each resonator's coefficients computed from its (F, BW) pair:
   r = exp(-pi*BW/fs), a1 = 2r cos(2pi F/fs), a2 = -r^2.
3. Cascade resonators for sonorants; parallel branch with amplitude
   controls for frication; sum; radiate.
State carried: resonator states (two samples each) + control tracks.
Refused/approximated: tract geometry (never computed); bandwidth
as free parameter (loss procedure absent).

CLAIMS CATALOG:
- Formant-as-knob: a frequency you dial. The geometry that would
  produce it is erased. Output equivalence without mechanism.
- Phoneme-as-substance: parameter tables per English sound ("the
  /a/ settings"). A vowel is a region of continuous articulatory
  space, not a point.
- "Naturalness" scored by listening tests: a reading of listener
  procedure, promoted to a property of the machine.

MINED FOR THE BUILD: the perceptual fact that F1/F2 placement
suffices for vowel recognition (a reading about listeners, used as
comparison target only); cascade-vs-parallel lesson (sonorants vs
frication need different source routing); 5 ms control-rate
precedent for articulation updates. The resonator-placement
procedure itself is REFUSED as design authority (seal theta): it is
the cheat B1's plant exists to distinguish.

## 3. Tube / waveguide models (Kelly & Lochbaum 1962; Story 1995-2013)

PROCEDURE MINED:
1. Specify area function A_i per section (from MRI data, or Story's
   neutral tract + two shaping modes + superimposed constriction).
2. Per sample: shift forward wave one section toward lips, backward
   wave one section toward glottis.
3. At each junction: scatter with r = (A_i - A_{i+1})/(A_i+A_{i+1}):
   transmitted = (1+r)*forward - r*backward_incoming; reflected
   part joins the opposite wave.
4. Boundaries: glottis reflection ~0.75-1.0 with source injection;
   lips reflection ~-0.85 plus radiation filter.
State carried: two wave arrays (forward/backward per section).
Refused/approximated: wall losses as stipulated constants; area
function frozen per frame, coarticulation by shape blending.

CLAIMS CATALOG:
- "The area function" as the tract's identity: a shape reading,
  useful, but the living tract is one continuous reconfiguration,
  not a sequence of shapes.
- "Vowel substrate" and "modes" (Story): eigenmode coefficients
  promoted to articulatory entities; the procedure underneath is
  weighted addition of shape templates.
- Lossless walls: granted; real walls vibrate and conduct heat —
  load paths priced as fudge.

MINED FOR THE BUILD: geometry-to-resonance procedure (areas ->
scattering -> emergent formants); length-scaling behaviour (longer
tube, lower formants) as B1's plant discriminator; Story's
constriction-superposition procedure for phrase gestures. Our
engine re-derives the propagation in (P, U) staggered form with
pattern rules (credit, drag, venting) instead of importing the
scattering equations as authority — same tube physics cut, our
bookkeeping.

## 4. LPC / vocoders (Makhoul 1975; CELP lineage)

PROCEDURE MINED:
1. Window a ~20 ms frame (Hamming).
2. Compute autocorrelation r[0..p]; Levinson-Durbin recursion ->
   predictor coefficients a_k and reflection coefficients.
3. Synthesis: run excitation (pulse train at measured F0, or noise)
   through all-pole filter G/A(z); poles sit on spectral peaks.
4. CELP adds: search excitation codebooks by analysis-by-synthesis
   through a perceptual weighting filter W(z) derived from A(z).
State carried: frame coefficients (quantized to line spectral
frequencies for transmission); decoder filter state.
Refused/approximated: phase (discarded); within-frame stationarity
(granted by windowing); excitation realism (the "robotic" receipt).

CLAIMS CATALOG:
- "The vocal tract filter" as an object the coefficients name: the
  coefficients are a prediction procedure's output; the tract is
  the carrier that procedure partially reads.
- "The residual" promoted to "the source": a subtraction leftover
  reified as a physical thing.
- Frame stationarity: speech granted static inside 20 ms; the
  window procedure produces the reading.

MINED FOR THE BUILD: perceptual weighting insight (hide error
under formants = vent perturbation where load already masks it —
our reconfiguration injection inherits this honestly); the
demonstration that ~10 poles carry telephony vowel identity
(comparison reading for B1 tolerances).

## 5. Neural TTS (Tacotron 2 + WaveNet 2018; VITS 2021; codec LMs)

PROCEDURE MINED:
1. Normalize text; map graphemes to phoneme symbols (G2P).
2. Encoder: symbols -> vectors; alignment (attention or predicted
   durations) expands vectors to mel-frame rate.
3. Acoustic model: predict log-mel spectrogram frames (magnitudes;
   phase discarded at this step).
4. Vocoder: generate waveform samples conditioned on mel frames
   (WaveNet: autoregressive distribution over mu-law classes;
   GAN/diffusion vocoders: learned inverse). VITS merges steps 2-4.
   Codec LMs: predict discrete audio tokens autoregressively.
State carried: network weights (the training corpus, frozen);
decoder state per frame/sample.
Refused/approximated: phase (invented by vocoder); mechanism
(none — the mapping is fit, not derived); duration as prediction
problem separable from articulation.

CLAIMS CATALOG:
- Mel spectrogram as "the sound": a lossy magnitude picture
  promoted to substance; the vocoder hallucinates the discarded
  phase. Many waveforms share one mel.
- Phoneme/token as atom: discrete symbols granted as speech units;
  articulation is continuous reconfiguration (mouth-map: aperture
  leads sound 200-300 ms, coarticulation throughout).
- Speaker embedding as identity: a vector promoted to "the voice";
  a voice is geometry + source behaviour + history of use.
- "Naturalness" (MOS): listener-procedure readings promoted to
  machine property.
- Loaded history unpriced: corpus frozen into weights with no
  ledger — history carried, drag unmapped. Our pattern prices
  exactly this: history is load, and load has costs that surface.

MINED FOR THE BUILD: duration/alignment as a real separable
procedure (our B4 drive is its biological counterpart: articulation
level leading sound); the empirical reading that listeners accept
plausible phase (why our tract's phase behaviour is a mechanism
question, not a fidelity emergency). Nothing else imported: no
tokens, no embeddings, no mel substance.

## 6. What the build assembles (mined procedures under PL rules)

- From source-filter: source drives tract; radiation differentiates.
- From tube models: areas -> propagation -> emergent resonances;
  constriction superposition for gestures.
- From Klatt: F1/F2 comparison targets only; resonator placement
  refused.
- From LPC: vent perturbation where masking load already sits.
- From neural TTS: alignment/duration as procedure; James's
  articulation series as the alignment signal (level, leading).
- From the pattern (ours): loaded history h per site; credit
  G/(1+h); drag manufactures load at mismatched boundaries;
  venting threshold; source load sags F0 and grows jitter;
  classical acoustics recovered as the h=0 cut.

V = procedures and readings. The entity catalogs above are refused
as design authority (seal restatement 1).

## 7. Words for the hum (perceptual vocabulary, mechanism-tied)

James: the sonifications sounded like "a strange hum I cant describe
it with my linguistic tools." Words, tied to mechanisms:

- VOWEL COLOUR: which vowel a sound resembles. Mechanism: F1/F2
  resonance pattern of the tract shape. /a/ open, /i/ bright-thin,
  /u/ dark-hollow.
- PITCH HEIGHT: how high the note feels. Mechanism: source pulse
  rate (a rate reading, not a property).
- ROUGHNESS: buzzy grating edge. Mechanism: non-harmonic energy —
  energy between comb lines, from jitter, noise, cascade injection.
- BREATHINESS: airy softness. Mechanism: noise mixed into source
  plus wide formant bandwidths (lossy resonances).
- STRAIN / PRESSED: effortful harshness. Mechanism: sharp glottal
  closure (rich high harmonics); in our engine, drive past the
  venting threshold.
- HOLLOW / MUFFLED: dark covered quality. Mechanism: low F2,
  steep spectral tilt.
- RINGING: self-sustaining tone. Mechanism: narrow bandwidths,
  low losses, high Q.
- SMEAR / BLUR: soft onsets, vowels bleeding together. Mechanism:
  loaded-medium dispersion — components arriving at different
  times because the medium remembers.

## Sources (labelled comparison readings)

- Fant, G. (1960). Acoustic Theory of Speech Production. Mouton.
- Peterson, G. E. & Barney, H. L. (1952). Control methods used in a
  study of the vowels. JASA 24(2), 175-184.
- Kelly, J. L. & Lochbaum, C. C. (1962). Speech synthesis. Proc.
  4th Int. Congress on Acoustics.
- Klatt, D. H. (1980). Software for a cascade/parallel formant
  synthesizer. JASA 67(3), 971-995.
- Makhoul, J. (1975). Linear prediction: a tutorial review.
  Proc. IEEE 63(4), 561-580.
- Story, B. H. (2005). A parametric model of the vocal tract area
  function for vowel and consonant simulation. JASA 117(5).
- Shen, J. et al. (2018). Natural TTS synthesis by conditioning
  WaveNet on mel spectrogram predictions (Tacotron 2). ICASSP.
- Lab: soundlab/voice.py, differential_sound/REPORT.md,
  mouth_map/REPORT.md, articulation_load/REPORT.md.

## Pricing update (2026-12-17): "noise" is undesignated, not a substance

James: "'Noise' in a signal = undesignated in the alphabet not
ontological noise." Noise-as-substance joins phoneme-as-substance
in the refused catalog. A component reads as noise only relative
to an alphabet that cannot designate it: turbulence is
undesignated in the harmonic alphabet and fully structured in a
turbulence alphabet (spectrum shaped by constriction geometry —
which is why /s/ and /ʃ/ differ, and why bar C1 can order them);
breath is undesignated in the vowel alphabet. The engine therefore
has no "noise source" as a thing added; it has a turbulence
source: propagation the harmonic alphabet cannot designate,
shaped by constriction geometry and jet velocity. Roughness and
breathiness above are re-read accordingly: not "noise mixed in"
but propagation designated in a wider alphabet than the harmonic
comb.

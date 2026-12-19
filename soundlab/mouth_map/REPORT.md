# Mouth Map — James's voice and mouth on one timeline (2026-12-17)

Source: 59.0s phone video (HEVC 1080x1920, 29.97fps, AAC 44.1kHz, 55MB).
James talks to camera for ~25s, then turns to a whiteboard. The mouth map
covers the face segment (0-22.5s); acoustics and transcript cover all 59s.
It was not a cloggy load: everything ran locally on downscaled proxies.

## What was measured, and how

Audio (16kHz mono): per-10ms RMS envelope, F0 by autocorrelation (60-400Hz,
parabolic peak, 5-point median smoothing), spectral centroid. F0 median
133.7Hz (p10 101, p90 227) on voiced frames. One builder bug was caught and
kept: the first F0 run produced garbage from a parabolic-interpolation
denominator flaw; the fix (curvature-gated, clipped shift) is in acoustics.py.

Transcript: faster-whisper (base model, local), 179 words with word-level
timestamps. It mishears "errors" as "eras" and "Tao" as "Tau"; the words are
readings, priced as such.

Mouth: YuNet face detection gives mouth corners directly per frame at 30fps.
Aperture is the vertical extent of a deviation-from-skin profile between the
corners (dark interior and bright teeth both count as deviation), with a
hysteresis bridge so the teeth valley between the two lip peaks does not
split the band. Two earlier proxies failed honestly and were replaced: a
skin-blob ROI caught neck and robe; a dark-line FWHM collapsed on teeth.
Validation against visual-grounding lip anchors at seven times: profile
aperture 26/20/23/6/13/17/22px against grounding lip-gaps
23/23/26/21/16/20/19px — agreement within a few pixels except 7.9s.
Frontal gate (nose near mouth centre, detection score > 0.85): 619 of 676
frames. Aperture jitter between frames: median 2px against a 7-27px range.

## The map: what couples to what

Loudness is the wrong carrier for the mouth. Aperture vs RMS correlation is
weak (r = 0.157 at +10ms lag, 210ms smoothing) and inside a block-permutation
null (null max-r p95 = 0.223). The honest reading: on this cut, aperture
does not track loudness beyond chance. Loudness rides voicing and effort;
the jaw rides vowel identity. Different carriers, different readings.

The mouth leads the sound. Two independent contrasts peak when the mouth
series is shifted about +200 to +300ms against the audio: speech-vs-pause
aperture contrast flips sign at +300ms (mouth more open during speech only
after the shift), and the bilabial-vs-open-vowel contrast peaks at +200ms.
Container stream offsets are under 70ms, so the lead is mostly articulation:
the jaw moves before the sound it shapes (coarticulation). At the +250ms
alignment the viseme ordering is correct: bilabial-initial words aperture
ratio 0.275, close-vowel (i) words 0.307, open-vowel (a) words 0.331.
Mouth width is widest for open-vowel words (0.403 of face width).

Aperture vs F0: r = 0.147 at +190ms lag — weak, same lead direction.
Aperture vs spectral centroid: r = 0.117 at +250ms. Aperture vs a crude
F1 proxy: null at zero lag. The closure-event test (aperture minima
followed by RMS rise) did not beat random on this cut; bilabial closures
here are brief and teeth stay visible, so minima are shallow.

Viseme clusters (k-means, 4 clusters on aperture+width): a closed cluster
(aperture 0.013, RMS 0.023 — the quietest), two mid/open clusters
(aperture 0.089/0.145, RMS 0.041/0.042), and a narrow-width cluster
(width 0.145). The closed cluster carrying the lowest RMS is the one
loudness coupling that survives: a closed mouth is quiet, an open mouth
is not necessarily loud.

## The whiteboard (second half of the video)

Transcribed from the board James turns to at ~25s:

  MOST COMMON Category Error
  Ratios of reconfiguration under constraint conflated with Static States

  Speedometer: Rate / Ratio — how many times more, A change between B
  Odometer: State / Static Value — How many, How many A, How many B

James's spoken gloss (transcript, 25-58s): the error is a conflation of
ratios of reconfiguration under constraint with static states; the
speedometer and odometer numbers do not mean the same thing, they are
different channels; most mathematics keeps only the state channel and
derives the rate channel from it; the two are different kinds
fundamentally.

## The connection: this mapping is the whiteboard, enacted

The mouth map is the speedometer/odometer distinction with a face on it.
Mouth aperture is a rate-side signal: a continuously varying opening, a
ratio of reconfiguration under constraint (jaw, lips, breath), measured
as a trajectory. Transcript words are state-side labels: static tokens
with boundaries, counted like odometer digits. The weak aperture-RMS
correlation and the strong viseme ordering say the same thing the board
says: the rate channel and the state channel are different channels.
Aperture does not predict the odometer reading (how loud, how many); it
predicts which configuration the system is passing through (which vowel,
which closure). Deriving the rate channel from the state channel — loudness
from aperture, or aperture from loudness — is the category error in
miniature, and the null result is its receipt. The ~250ms mouth lead is
the speedometer moving before the odometer ticks: reconfiguration first,
state label after.

## Honest limits

One speaker, one video, phone microphone, room reverberation, 360px-wide
frames. Aperture is a profile proxy, not lip landmarks: error a few pixels,
worse at 7.9s and during head turns (gated out). Whisper timestamps carry
their own error (tens of ms, plus word errors). Lag resolution is one
video frame (33ms) on the mouth side. Correlations are readings on this
cut; the permutation null is reported so the weak ones are not oversold.
What would strengthen it: a second video, higher frame rate, and lip
landmarks from a dedicated model.

## Artifacts

- acoustics.csv (10ms RMS/F0/centroid), mouth.csv (30fps aperture/width),
  transcript.json (179 words, timestamps), alignment_final.json
- shots/aligned_panels.png — waveform/RMS, F0, mouth, words on one timeline
- shots/aperture_rms_scatter.png — the weak loudness coupling, annotated
- shots/mouth_crops.png — mouth at closures, open vowels, and a pause
  where the mouth is already opening for the next phrase
- Code: acoustics.py, transcribe.py, mouth_track3.py, align.py, render.py

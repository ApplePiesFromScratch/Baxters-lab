# Differential Sound — sound as differential propagation

Built 2026-12-17 at James's charge: "investigate the shit out of
sound and remember what we just learned. Apply the rigor at the
start." The seal (SEAL.md, commit 5ea573a; restatements 26908bf,
7b2f3a3, 300fb69) was committed before any sim code ran. Every rule
derives from framework/USEFUL_PATTERN.md with derivations in the
seal. No imported rules govern the design: classical acoustics
appears only as labelled comparison readings. The check script
check_dsound.py ran all sealed bars from /tmp; its printed output is
the source of every number below.

## The mechanism, plainly

A medium is sites carrying readings (v, r) and a loaded history h:
the accumulated relational structure of what has passed through.
Propagation credit on an edge is c0 * G/(1+h) — available gradient
against loaded history — so loaded sites pass readings slower.
Passage loads the site: load increments with |r|, because rate
events are the interactions. Where gradient demands mismatch, drag
manufactures load at the interface. Load vents two ways: a
continuous leak back into the field (three fifths returning as
neighbour perturbation) and capacity reconfiguration above cap=6,
venting toward half capacity in pulses. Radiation at boundaries is
an absorbing layer. That is the whole machine: credit, load, drag,
vent. Sound, on this cut, is what those four maps do to a reading.

## S1 — dispersion as loaded history

Steady-state phase speeds (spatial phase unwrap across probes,
check_dsound.py S1 procedure) at wavelengths 80/60/40/30/20 cells:
0.3567, 0.3523, 0.3102, 0.2825, 0.2436 cells/latch — strictly
decreasing in carrier frequency, while mean loaded history rises
0.67, 0.68, 1.06, 1.49, 2.29. Higher-rate components load the
medium faster (load increments with |r|), the credit falls, and
the component slows on its own history. Dispersion here is not a
material constant pasted onto the medium; it is the medium
remembering passage at different rates.

Plants flip as the seal required. Load-free (h frozen 0): speeds
0.4412-0.4466 across wavelengths 60-20, spread 1.23%, no monotone
trend — non-dispersive propagation recovered as the h=0 cut.
Output equivalence on that cut with classical linear propagation;
totality divergence named: the load-free medium has no history,
so it cannot disperse, drag, or cascade. The |v|-weighted plant
(load increments with |v| instead of |r|) saturates h at capacity
for every frequency and the ordering dies (speeds ~0.165-0.169,
one alias reading refused by the unwrap procedure). The shuffled-
gradient plant breaks the ordering (0.3336, 0.3073, 0.2791,
0.2810, 0.3193). Tier: EMPIRICAL on this cut; the integer
fixed-point twin agrees on ordering sign (fronts 39 vs 38 cells,
margin 1 cell — priced as thin).

Labelled comparison reading: classical dispersive media assign
frequency-dependent phase speed by material law (e.g. Kramers-
Kronig-consistent constitutive relations). The shape agrees
(speed falls with frequency on this cut); the mechanism differs —
here the dependence is endogenous, produced by loading, and
vanishes at h=0. Agreement in output on one cut, divergence in
totality.

## S2 — drag at boundaries

Interface load excess (interface-window h minus bulk baseline,
check_dsound.py S2 procedure) at support mismatch
m = 0, 0.25, 0.5, 1, 2: -0.013, 0.131, 0.382, 0.756, 0.941 —
strictly increasing. Drag load total: 0.072, 0.252, 0.463, 1.000,
2.283. The matched plant reads excess -0.013, ratio 0.014 of the
m=2 reading, under the 0.05 bar in SEAL.md restatement 3
(commit 300fb69). An impedance boundary in pattern terms is a
standing gradient-demand mismatch, and the mismatch manufactures
load at the interface beyond any reflection bookkeeping: the
boundary is a load source, not only a mirror.

Standing mismatch (continuous drive, interface-edge drag
generation in the final 1000 latches): m=1 reads 0.8657, m=0
reads 0.0009. The standing mismatch keeps generating load; the
matched boundary's generation is two orders down. This is the
DP instrument's static-shuffle finding in sound form: a permanent
mismatch is a permanent load source. Tier: EMPIRICAL on this cut.

Labelled comparison reading: measured reflected amplitude ratios
rise with m in the same direction as the classical coefficient
(G2-G1)/(G2+G1) (values in results.json). The classical reading
prices the reflected wave; it does not price the interface load,
because its medium has no history to load.

## S3 — venting threshold in sound

Harmonic distortion (energy outside the fundamental, FFT
procedure in check_dsound.py) across drive amplitudes
0.5..10: with venting, distortion stays under 0.06 through A=3
(one resonance reading 0.118 at A=1, priced in restatement 3),
then rises 0.178, 0.133, 0.092, 0.201, 0.258. Sustained crossing
of 0.10: A* = 8. With venting disabled, sustained crossing at
A* = 1 and distortion reaches 0.833 at A=10, peak load running
to 35 against capacity 6 in exploratory runs. Load-free reads
0.011 at every amplitude — the window-artifact floor of the FFT
procedure; no cascade exists on the linear cut.

The mechanism: drive loads the cavity; load lowers credit
unevenly (loaded sites slow more), the waveform steepens, and
harmonics grow. Venting holds the threshold eight times higher
in drive amplitude. Cascade here is not an imported nonlinearity
term; it is load-dependent credit compounding — demand exceeding
gradient until reconfiguration (distortion) is the only vent
left. Tier: EMPIRICAL on this cut; A* moves with the stipulated
constants (lam, cap, vent, leak named in SEAL.md).

Audible artifacts: s3_clean_A1.wav (cavity probe at A=1, venting
on) and s3_cascade_A8_novent.wav (A=8, venting disabled).
James's ears are a route for the distortion reading; the FFT
procedure's numbers stand regardless.

## S4 — the whirlpool in sound

Driven centre site in a bounded 2D medium with radiation venting
at the boundary (check_dsound.py S4 procedure, drive 4.5,
vent 3.0, leak 0.002): centre-site mean load 4.537 against ring
mean 3.154; centre maximum 6.39, bounded under 2*cap; outward
energy flux (edge energy-current proxy named in the seal) mean
0.156 over the final window; centre minima dip to 3.003, below
ring mean, with 47 vent pulses (single-latch drops > 0.5) in
the final 2000 latches. The centre remains the load maximum and
simplicity leaves it as pulses — flux, not residence — matching
the DP instrument's B4 outcome on an independent cut. The
novent plant reads centre maximum 775.8: without venting the
centre runs away and the ring follows (ring mean 25.22).
Tier: EMPIRICAL on this cut. The strong whirlpool reading
(centre simplicity as a low time-averaged residence) stays OPEN
for other cuts, as it did in the DP instrument.

## S5 — RATE revisited (summary; full section in S5_SECTION.md)

The sensitivity-priced compensation load defined in SEAL.md
(commit 5ea573a, S5 bar) ranks against the twin's per-place G2
shortfall (Spearman -0.90): that claim is OPEN by the bar stated
in SEAL.md before the S5 run. The diagnostics price the
instrument's refusal: sensitivities priced at the flow reference
read near zero at places 2-4 because that reference is
coordinate-ascent output sitting at a stationary point, exactly
where the twin travels farthest. The mechanism readings
underneath support the loaded-history picture as EMPIRICAL
pricing: place 3's shortfall is mostly inherited from place 2's
excursion (0.2654 of 0.2729), and place 4's narrow B damages on
reference upstream but gains on twin upstream — same
coordinates, sign decided by arriving history. The
discriminating experiment named in the seal stands:
search-path load tracking on a v12 hunt rerun.

## What the investigation says back to the pattern

Three readings the sound cut produced. First, dispersion can be
endogenous: a medium that loads from passage disperses because
components load it at different rates; the load-free cut
recovers classical non-dispersion exactly where history is
zero. Second, an impedance boundary is a standing load source,
not only a reflector — mismatch manufactures load continuously,
so boundaries in loaded media are thermodynamic objects with a
generation rate, priced here at 0.8657 load units per 1000
latches at m=1 against 0.0009 matched. Third, the cascade
threshold in sound is a venting boundary: distortion ignites
where load-dependent credit compounds faster than venting
removes load, and disabling venting moves the threshold by a
factor of eight in drive amplitude. Each reading is EMPIRICAL
on its cut with constants named; generality across physical
media is OPEN and not claimed — this is a pattern-native
medium, and any claim about air needs its own cut.

## Limits, named

Constants stipulated: c0=0.20, lam=0.02, kd=0.05, cap=6,
leak=0.002, perturbation share 3/5. Thresholds and speeds move
with them. The 1D lattice carries small numerical dispersion
(load-free spread 1.23% on the priced sub-cut). The exact twin's
margin is 1 cell. S4's flux is a named proxy (edge energy
current), not a calorimetric reading. First check run failures
(S1 plant spread, S2 ratio bars, S3 resonance crossing, S4
centre/ring saturation, Fraction denominator growth) are kept
in SEAL.md restatement 3 with their cases; no bar was loosened
without a case, and two bars were met by improving the
measurement instead (interface-local drag, sustained crossing).

## Audio-render correction (2026-12-17, James's listening)

Case: James listened to the first wav renders and reported
s1_packet_loaded silent then a burst at the end, the others very
quiet. Diagnosis by re-analysis (render_audio.py docstring
carries the numbers): the first write_wav mapped 1600 latches to
2.0 s at 8 kHz, placing every carrier at 7-13 Hz — 100% of
spectral energy below 50 Hz, infrasonic on a phone speaker.
Digital peaks were already -1.94 dBFS, so the quiet was a
pitch-mapping failure, not a gain failure: latch time carries
no intrinsic Hz and the mapping spent it badly. The
silence-then-burst was genuine late arrival inside a window
that started at drive time with the probe 340 cells away:
fresh onset 0.95 s, loaded onset 1.39 s, loaded energy
centroid 1.62 s of a 2.0 s file. Not truncation (energy in the
final 100 latches ~ 0 at T=1600, 4000, and 8000 alike) and not
a scaling bug. Loaded arrival is ~300 latches later than fresh
(centroids 1296 vs 1004 latches) — the physics was in the file;
the window and the carrier hid it.

Fix (render hygiene only; no S1-S5 verdict changes — every bar
above was read by check_dsound.py procedures on latch-domain
series, never on these wavs): render_audio.py re-renders all
four artifacts at 44100 Hz, 16-bit PCM. S1 pair: 4000-latch
capture, Hilbert envelope and phase resampled at 55
samples/latch with phase scaled so the carrier sits in the
audible band (measured peaks 155 Hz fresh, 204 Hz loaded —
relative frequency structure preserved, carrier transposed
because latch time has no intrinsic Hz); common time origin
with the fresh 5%-energy point at 0.30 s so the loaded
packet's extra ~0.36 s travel delay stays audible (centring
each file separately would erase the delay being
demonstrated). S3 pair: 106000-latch steady-state runs
resampled at 1.35 samples/latch (fundamental ~182 Hz,
harmonic ratios untouched), both files through the same
zero-phase 40 Hz high-pass to remove the cascade probe's
inaudible 0-30 Hz baseline wander (53% of its energy,
RMS-inflating; clean tone 99.9% above 120 Hz). All four
RMS-normalized to -15 dBFS over the full file; peaks read at
or below -2.2 dBFS under the readback procedure (wave-module
re-analysis of the written files, printing onset, peak, and
RMS per file); 10 ms fades. Stats and envelopes from that
same readback procedure: shots/wav_envelopes.png. Onsets after the fix:
fresh 0.15 s (5%-energy 0.30 s), loaded 0.59 s (5%-energy
0.72 s), S3 pair immediate sustained tones. render.py's audio
section now delegates to render_audio.py so the broken mapping
cannot regenerate.

## Files

dsound.py (simulator), check_dsound.py (sealed bars, rerunnable
from any directory), render.py, render_audio.py, results.json,
shots/ (dispersion, boundary, threshold, whirlpool, load_field,
s5_load_vs_shortfall, wav_envelopes), s5_rate_revisited.py +
S5_SECTION.md, wavs (s3_clean_A1, s3_cascade_A8_novent,
s1_packet_fresh, s1_packet_loaded). Every number above came out of
check_dsound.py's run or s5_rate_revisited.py's run.

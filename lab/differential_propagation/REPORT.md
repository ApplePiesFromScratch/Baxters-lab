# Differential Propagation — the Useful Pattern as an instrument

Built 2026-12-17 at James's charge: "Now build with it." The seal
(SEAL.md, commit 2a773c6, restatements 8093e73 and 6b9b045) was
committed before any sim code ran. Every update rule is derived
from framework/USEFUL_PATTERN.md; the derivation of each rule,
with the pattern lines it comes from, is in the seal. No imported
rules: no diffusion equation, no borrowed automaton rules, no
classical stability criterion. The check script check_dp.py ran
all six sealed bars; its output is quoted below by bar.

## The mechanism, plainly

Each site carries a loaded history h: how much relational
interaction the pattern has accumulated. Loaded history sets
gradient demand (demand = h). A pattern spreads to a neighbour at
credit rate G/(1+h) — available gradient divided by one plus load —
so unloaded patterns move at full gradient support and loaded ones
slow in exact proportion to their history. Spreading loads the new
site further. Where two histories with different demands meet, the
mismatch is drag: it slows propagation across the interface and
adds load there. When a site's load exceeds its local capacity —
the available gradient read in load units — the pattern
reconfigures: it vents simplicity at a bounded rate toward half
capacity, and the vented simplicity arrives at neighbours as
perturbation, three fifths of it returning as load, two fifths
genuinely returned to the field. That is the whole machine: load,
drag, vent, perturb. Everything below is those four maps running.

## B1 — simplest patterns propagate fastest (exact route)

Front radius after 60 latches on a flat field, seed load h0:
h0=0 → 23 cells (speed 23/60); h0=2 → 14 (7/30); h0=5 → 8 (2/15);
h0=10 → 5 (1/12). Strictly decreasing, exact Fractions, loading on.
The front slows as it travels because propagation itself loads the
new sites: the pattern carries its history with it and pays for it
in speed. Tier: FORCED-on-cut (exact arithmetic on the rules in SEAL.md, commit 2a773c6). The 3D second cut (float route, reported not barred) reads
radii 14, 4, 2 for h0 = 0, 5, 10: ordering holds in three
dimensions on this cut.

## B2 — drag, priced (exact route)

Pattern A (load 2) crossing ten columns of territory whose demand
mismatch is m: crossing latches 33, 55, 66, 99, 165 for
m = 0, 1, 2, 4, 8. Slowdown factors exactly 1, 5/3, 2, 3, 5 — the
drag factor (1 + m/2) from SEAL.md R3 read back without distortion. The
interface drag-load gain per site reads 0, 11/4, 33/5, 99/5, 66:
drag is not only friction, it is a load source at the interface,
monotone in mismatch, zero exactly at matched demands. Tier:
FORCED-on-cut.

## B3 — the venting threshold

Uniform drive 1/5 per latch, capacity 8. The sweep found a
critical vent rate v* = 7/10, with the transition one sweep step
wide: at vent 3/5 the peak site load reads 482.8 and a runaway
cascade occurs; at 7/10 peak load reads 8.5 and no cascade occurs
in 300 latches. Below v* peak loads read 454.6, 535.5, 795.3,
1765.7, 919.9, 482.8 — the field does not merely overload, it
runs away, because drag manufactures load from mismatch and
mismatch grows with load. The naive balance — vent rate times the
unreturned share (2/5) covering drive (1/5) — predicts v* = 1/2.
The measured threshold is 7/10. The difference is drag generation:
mismatched neighbours manufacture load the naive balance never
priced, so the centre must vent faster than bookkeeping alone
suggests. That gap, 1/2 predicted against 7/10 measured, is the
drag term's receipt. Tier: EMPIRICAL on this cut (float sweep,
exact-route agreement priced in B6).

## B4 — the whirlpool, priced honestly

At the parameters named in SEAL.md B4 (seal commit 2a773c6; centre drive 1 per latch, vent rate 2),
the outcome is (b): the centre does not simplify. Centre mean load
reads 319.22 against ring 6.50, with outward flux 3.456 per latch.
The mechanism: at vent 2, drag feedback at the driven centre
manufactures load faster than venting removes it, so the centre
runs away while the ring stays bounded — a cascade nucleus with a
calm rim. The vent-off plant reads centre 1088.5, ring 91.9, flux
0: without venting, drag alone carries load outward and the ring
explodes too. The plant discriminates, as the B4 bar in SEAL.md (commit 2a773c6) required.

The vent probe (exploration beyond the B4 point named in SEAL.md) prices the
regime boundary: vent 3 bounds the centre at 7.55, vent 4 at 7.02,
vent 8 at 6.09, against ring 6.17, 6.09, 5.91, with outward flux
sustained near 1 per latch. So the whirlpool claim splits on this
cut. Outward propagation from a driven centre: supported — flux
persists and the ring sits elevated above background. Simplicity
re-emerging at the centre as a lower time-averaged load: refused
on this cut — the centre remains the load maximum at every vent
rate probed, approaching the ring from above as venting rises.
What re-emerges at the centre is episodic: vent pulses drop centre
load toward half capacity repeatedly (centre minimum in the final
window reads below the ring mean at high vent), and simplicity
leaves as flux rather than residing as a low mean. "Unable to vent
simplicity fast enough" is quantified by the probe: between vent 2
and vent 3 at this drive, the centre crosses from runaway to
bounded. Tier: EMPIRICAL on this cut; the strong whirlpool reading
(centre simplicity as residence) stays OPEN for other cuts —
higher drive with proportionally higher vent, or a drag term that
saturates, could read differently.

## B5 — plants

Incoherent gradient field (capacity re-permuted every latch):
cascades occur at the flat-field v* = 7/10, and the threshold
shifts to 4/5. Gradients no pattern can remain stable in cost
extra vent capacity — the threshold structure is damaged exactly
where the text prices stability. Static shuffle (capacity permuted
once): no threshold in the swept range at all; cascades at every
vent rate, peak load 14898 at vent 1. The mechanism is stronger
than the seal predicted: heterogeneous capacities settle sites at
permanently different loads, so demand mismatch never switches
off, drag manufactures load forever, and no vent rate in range
balances it. A standing mismatch is a standing load source.
Load-free plant: zero cascades, drag total exactly 0, front radius
30 in 30 latches — full speed, no drag, matching the P2 bar in SEAL.md. No-
reconfiguration plant: peak load 484.0 against the 10*cap = 80
bar — without venting the mud never breaks, and drag feedback
carries growth far past linear accumulation.

## B6 — exact and float routes, compared on named cuts

B1 radii agree on both routes on the B1 cut (81x81, 60 latches): [23, 14, 8, 5]. Reduced-grid B3
(21x21, 150 latches): exact-route v* = 7/10, float-route v* =
7/10. The float sweeps above read the same threshold the exact
arithmetic reads on the reduced cut.

## What the instrument says back to the pattern

Three readings the pattern text did not state but the instrument
produced. First, drag is generative, not only resistive: mismatch
manufactures load, which is why the measured venting threshold
(7/10) exceeds the naive balance (1/2). Second, a standing demand
mismatch — capacities or histories that settle at permanently
different loads — is a permanent load source; the static-shuffle
plant never stabilizes at any vent rate swept. Third, simplicity
at a driven centre is a flux, not a residence: the centre pulses
simplicity outward and remains the load maximum. Each reading is
EMPIRICAL on this cut, with the constants named below.

## Limits, named

The constants are stipulated: delta_load 1/10, drag slowdown 1/2
per unit mismatch, drag load 1/20, perturbation share 3/5,
capacity 8. Thresholds are exact given those constants and move
with them; mapping the threshold surface over (perturbation share,
drag load) is the next instrument, OPEN. Value dynamics are
bookkeeping only — load dynamics carry every claim. Adjacency is
a 4-neighbour 2D lattice, a cut; the 3D B1 cut agrees on ordering.
The cascade definition was restated twice before the check ran
(SEAL.md cases): episode size alone read bounded venting cycles
as cascades, and mean-load growth read the loading transient as
runaway. The shipped definition — at least 10 sites reconfiguring
with peak load beyond 2*cap — is the boundary-exceedance reading
the text states.

## Files

dp.py (simulator, exact and float routes), check_dp.py (sealed
bars, rerunnable), render.py, results.json, shots/ (front speed,
threshold, whirlpool profiles and frames, cascade frames),
index.html (interactive field: vent, drive, capacity and
perturbation sliders; whirlpool drive button). A map that pays
for its ink: every number above came out of check_dp.py's run,
and the run is rerunnable from any directory.

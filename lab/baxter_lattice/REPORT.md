# Baxter lattice — a 3D lattice built and judged with PL rules only

James's charge (2026-12-17): "Build your own lattice and make it 3d why
not", then the correction that governs this build: "Dont import rules.
Our model only be careful." The first seal defined stability by
spectral radius; James's correction refused that imported criterion,
and the seal was restated with the case named (SEAL.md, commits
71857b4 -> 8017cad). Every design rule below derives from PL/RATE
mechanics. Classical lattices appear only as labelled comparison
readings on the same bench.

## The lattice

The Baxter lattice is a layered Eisenstein stacking. In-plane basis
a1 = (1, 0, 0) and a2 = (1/2, sqrt(3)/2, 0) puts six touching
neighbours in each layer at distance 1. Layers sit at z = n*h with
h = 1. Each layer is offset by the Eisenstein heading (1:0) in
(a1:a2) coordinates, so carriers in layer n+1 sit over the midpoints
of A-A edges in layer n. Stacking accumulates the offset (ABC), and
the third basis vector is a3 = (1/2, 0, 1). Every squared inter-site
distance is rational, and verify.py enumerates the shells exactly:
6 sites at d^2 = 1, 4 at 5/4, 4 at 7/4, 8 at 11/4, 6 at 3, 4 at
13/4, 8 at 4.

The lattice is for propagation. Carriers hold (value, rate) readings,
and rate load moves neighbour to neighbour under the framework's own
load mechanics. Density and kissing number are geometric readings
reported for orientation; neither selected the lattice.

## Stability in RATE's own terms

The stability definition comes from the framework kernel and the
mechanism rules, not from linear algebra. The kernel
(framework/kernel/pl/PROCESS.py) defines Reading(v, r) over exact
fractions, the Leibniz mix (a,b)*(c,d) = (ac, ad+bc), rate(P,G) =
P.r/G.r, and Theta refusal when a reading cannot be produced. The
mechanism rules (framework/kernel/mechanism) price propagation by
load: demand is own load plus coupled loads (drag), speed is support
over support-plus-demand, demand over theta reconfigures, venting
conserves load to a ledger, and history accrues as patterns
propagate.

The bench transcribes those rules onto a neighbour graph. Channels
connect sites with d^2 <= 2. Each carrier holds load r_i on a uniform
support field v_i = 1. One latch computes demand_i = r_i plus the
mean neighbour load, moves outflow_i = r_i/(1+demand_i), lets moved
load accrue a history factor (1+eta) in transit, and vents any load
above the budget THETA to the ledger as a counted refusal event.
Verdicts use the framework's overflow vocabulary: a run settles when
it reaches a fixed point that is one global reading (max change
below 1e-9, no vents that latch, final spread below 1e-6); the
growth cut asks whether load stays bounded or cascades.

The bench holds carrier count equal at N = 512 on torus supercells
for every lattice. Seeds are a slab (r = 6 on half the layers) and a
spike (r = 4 on the central carrier), with THETA = 5 and eta = 0 on
the primary cut. The composite RATE score ranks unsettled seeds
first, then slab vents, slab peak demand, slab settle latches, spike
settle latches, and spike peak demand.

## Selection: a plateau, and what it means

select_lattice.py ran the sealed grid: offset parameter u = k/24 for
k = 0..3, h^2 from the touching spacing upward in steps of 1/60,
both stackings, 248 points. Every grid point settled on both seeds
and read BOUNDED on the growth cut. The best composite is shared by
78 points, and the sealed tie-break (smaller denominators, then
ABAB) selected u = 0, h^2 = 1, ABC.

The plateau is the mechanism, and verify.py prices it exactly. The
chosen lattice's channel graph is isomorphic to BCC's channel graph
under the explicit relabeling (i,j,n) -> (-i, -i-j, n), checked by
set equality on neighbour offsets in verify.py. RATE propagation on
channels with d^2 <= 2 reads the graph and the seed layering; it
cannot read shell distances inside channel reach. The chosen
lattice and BCC therefore produce the same readings on the bench cut
(d^2 <= 2 channels, N = 512 torus, slab and spike seeds, by the
rate_bench.py procedure: 1792 vents, slab settle 2523 latches, spike
settle 98 latches) while
their geometries differ: shells 6@1, 4@5/4, 4@7/4 against BCC's
8@1, 6@4/3, density 0.6046 against 0.6802, kissing 6 against 8.
Inside the plateau, geometry is free: plateau densities run from
0.5408 to 0.7210 at the same propagation readings on that bench cut,
and the
touching member h^2 = 3/4 (density 0.6981, kissing 10) propagates
exactly as the chosen h^2 = 1 member does, by the bench readings in
select_results.json.

On the primary channel cut the chosen lattice beats SC on the RATE
composite (1792 vents against 1920, slab settle 2523 against 2610
latches, by the bench procedure in rate_bench.py). It ties BCC, and
FCC and HCP settle faster (2087 slab latches, 1664 vents). The beat
verdict is conditional on the declared bench, and the sensitivity
cuts price that conditionality: at d^2 <= 1 the chosen lattice's
layers sever (interlayer d^2 = 5/4 exceeds the cut) and both seeds
read UNSETTLED, while at d^2 <= 3 the chosen lattice beats no
classical graph on vents. Channel reach is part of G, and the
report names it wherever the verdict is used.

## Bars, by their procedures

B1 (density reading): the closed form pi/(3*sqrt(3)) = 0.6045997881
from the cell-volume procedure in lattice.py. The independent route
in verify.py (scrambled-Sobol quasi-Monte Carlo in the fundamental
cell, 8 replicates of 2^22 points, explicit candidate-site search)
reads 0.6045900 with replicate spread 1.9e-5, an absolute difference
of 9.8e-6 against the 1e-4 bar. Voxel cell-counts read 0.6045961
at 128^3 and 0.6045967 at 256^3.

B2 (kissing reading): exact Fraction enumeration in verify.py counts
6 sites at d^2 = 1, the box-coverage check confirms the enumeration
box contains the whole shell, and float brute force counts 6 by its
own procedure. The minimum squared distance is exactly 1, so no
overlap exists at the chosen parameters by that enumeration.

B3 (RATE stability): by the bench procedure in rate_bench.py, the
slab seed reads VENTED and settles at latch 2523 (1792 vents, ledger
250.41, final spread 3.0e-7), the spike seed reads CLEAN and settles
at latch 98 with zero vents, and the growth cut (eta = 1/16) reads
BOUNDED: vent rate stationary at 512 per latch over the final 200
latches, load capped at the budget. The exact-Fraction twin (N = 64
cut, 10 latches, run_fraction_twin) agrees with the float dynamics
to 2.2e-16. The twin also produced a load reading of its own:
denominator bit-length triples per latch (7, 30, 97, 300, 910,
2740, 8231, 24702, 74116, 222357), geometric load growth in the
exact carrier, measured by the twin procedure.

B4 (plants): the SC density path reads pi/6 by the cell-volume
procedure. The severed-channel offset plant (atop stacking, h^2 =
9/4) reads UNSETTLED on both seeds and a strictly worse composite by
the bench procedure. The theta-budget plant flips the spike verdict
from CLEAN at THETA = 5 to VENTED at THETA = 2 (1 vent, ledger 1.2),
by the bench procedure at the tightened budget.

Two plants caught definitions during the build, and both catches are
kept. The severed-channel plant first exposed per-component fixed
points masquerading as settled: disconnected layers sit uniform with
zero change while the slab discontinuity survives, so settle now
requires global spread below 1e-6 (seal amendment, commit 6ca759b).
The same plant then exposed vents-first composite ordering rewarding
non-propagation, so unsettled seeds now rank first in the composite
(seal amendment, commit e138f21). The 600-latch bench length also
failed its coverage floor (every graph UNSETTLED on the slab seed)
and was restated to 5000 latches with the case named (commit
85cfba0).

## Tiers and open readings

Density and kissing readings are FORCED-on-cut by exact enumeration.
Bench verdicts are FORCED-on-cut within the declared bench. The
beat-SC verdict is CONDITIONAL on the bench parameters (seeds,
budget, channel cut d^2 <= 2), with sensitivity cuts reported above.
The graph-isomorphism claim is FORCED-on-cut by the explicit offset
map in verify.py. Classical densities and optimality results appear
only as comparison readings.

Open: whether a different channel law (distance-weighted channels,
or channels from the Delaunay reading) breaks the plateau in the
family's favour; whether the plateau's denser members (h^2 = 3/4)
should be the named representative for geometry-facing uses; and a
VR station for the lattice, which the desktop page does not yet
provide.

## Deliverables

Interactive page: index.html (hand-written canvas 3D renderer, no
external libraries; orbit, bonds toggle, lattice switcher, layer
build animation, RATE propagation with theta and eta sliders and a
load readout). Renders: shots/lattice_portrait.png,
shots/layers_top.png, shots/rate_bench_chart.png. Code: lattice.py
(exact shells), rate_bench.py (PL load dynamics), select_lattice.py
(selection under SEAL.md as restated at commit e138f21), verify.py
(bars B1-B4), render.py. Results:
select_results.json, verify_results.json. Seal: SEAL.md (restated
with cases). Headless screenshot of the page was refused by the
local chromium policy in this environment; the page logic was
exercised headlessly in node instead (spike CLEAN at THETA = 5,
VENTED at THETA = 2, by the node run recorded in the build log).

# Eisenstein lattice circle packing — can we beat it? (2026-12-17)

James's charge: "Eisenstein lattice for packing circles. In your lab.
See if you can beat it. Rigor before starting. Play with that have fun
and learn as you go."

The seal (`SEAL.md`, committed before any run) names four cuts, because
"beat it" is a different claim on each. The short answer: on the cut
where Thue's theorem stands guard, nobody beats it and the theorem is
the interesting object. On the finite cut, the lattice loses at 25 of
29 values of n, and our optimizer matched the published optima at most
of them. On the unequal cut, the density walks straight past the
Eisenstein value at generation 3 — the equal-circle assumption was the
load-bearing wall all along.

## Cut A — infinite plane, equal circles: the theorem is the wall

The Eisenstein lattice is the triangular lattice read through the
Eisenstein integers Z[w], w = e^{2pi i/3}, norm N(a+bw) = a^2 - ab + b^2.
The primitive cell is a rhombus of side 2r at 60 degrees, area
2*sqrt(3)*r^2, holding one circle. The density is therefore
pi/(2*sqrt(3)) = 0.9068996821171089, computed by the cell-area path in
`cut_a_exact.py` and matching the closed form to float precision, with
a 40-digit Decimal cross-check. Bar B1 passes: the norm-1 shell of
Z[w] has exactly 6 elements — the six units — so the kissing number
comes out of the arithmetic, not out of a picture. The norm-3 shell
also has 6, the norm-7 shell 12, the norm-9 shell 6; the shell counts
are the lattice's fingerprint.

What does Thue's theorem rest on? The load-bearing step is a local
bound: triangulate the centres (Delaunay), and bound the share of each
triangle covered by the three circle sectors at its corners. For the
equilateral triangle of side 2r the share is exactly pi/(2*sqrt(3)) —
the sector area (half a circle) over the triangle area sqrt(3)*r^2 —
and Thue's argument shows no triangle, of any shape, with corners at
packing centres, beats that share. Sum over triangles and the global
density bound follows. The proof is sketched here, not formalized in
this lab; the tier says so. Tier: FORCED-on-cut (theorem, proof
sketched, the local-bound step named). The plant runs the square
lattice through the same code path and reads pi/4 = 0.7853981634, so
the density path is not tuned to its answer.

The mechanism, plainly: in the infinite plane the boundary costs
nothing, so the only bill is the local waste between three mutually
tangent circles, and the equilateral arrangement minimizes it. Six
neighbours is not a preference; it is what the norm form counts.

## Cut B — finite container: the lattice loses, the boundary is the bill

Pack n unit circles in the smallest enclosing circle, n = 2..30. The
lattice baseline is the best truncation found by searching offsets
across the fundamental cell (86 offsets, n nearest centres, minimal
enclosing circle). The optimizer is penalty descent plus an SLSQP
polish with analytic Jacobians, seeded from the lattice with noise
restarts. Every claimed winner was re-read by `checker.py`, a separate
program that takes positions only, refuses any overlap beyond 1e-9, and
recomputes the enclosing radius by brute force over candidate circles.

Result: the optimizer beats the lattice at 25 of 29 values of n. Bar
B2, sealed in SEAL.md (commit 2f1931b) at 3 wins re-read by checker.py, reads 25 under that re-reading procedure. The four ties are
n = 2, 3, 6, 7, where the lattice truncation is already optimal — n = 7
is the famous centre-plus-six. Against the published optima
(Packomania, read 2026-12-17, tier STIPULATED), the optimizer matches
to six decimals at 21 values of n and lands within 0.09 at the rest
(worst: n = 30, gap +0.086; n = 28, +0.059). Matching independently
published optima is the witness that the optimizer is finding the real
structures, not numerical noise. Tier: EMPIRICAL (optimizer plus
independent checker; global optimality is claimed only where the
published table's own bold-face marking asserts it).

The n = 10 picture shows the mechanism. The lattice truncation is a
tidy 3-4-3 block, R = 4.0000, wasting crescents at the top and bottom.
The winner bends the rows around the boundary, R = 3.8130, because in
a finite container the bill is dominated by how the outer ring meets
the wall, not by interior perfection. As n grows the finite density
n/R^2 climbs toward 0.9069 from below — boundary debt amortizing —
which is Thue's theorem seen from underneath: the lattice is the
limit the finite packings approach, not a finite champion.

Plants: an overlap-permitted plant (winner shrunk 8 percent toward
its centroid, "better" radius) is refused by the checker with worst
gap -0.16. Shuffled radii with the same total area, expanded to
feasibility, lose on density at n = 10, 19, 30 (0.574 vs 0.688; 0.595
vs 0.803; 0.591 vs 0.760) — random inequality is not the Apollonian
trick; the trick is inequality fitted to the gaps.

## Cut C — unequal circles: the wall was the word "equal"

The integral Apollonian gasket from curvatures (-1, 2, 2, 3), grown by
Descartes' theorem. Every curvature is an exact integer; the density
at each generation is the exact rational sum of counts over k^2. The
density exceeds the Eisenstein value at generation 3 (0.9259, with only
56 circles), reaches 0.9715 at generation 5 and 0.9977 at generation
12 (1,062,884 circles), each value the exact counts-over-k-squared sum computed by cut_c_apollonian.py. Bar B3 (SEAL.md, commit 2f1931b; procedure: cut_c_apollonian.py exact counts-over-k-squared sum per generation) is met at generation 3 against its generation-12 bound. Tier:
FORCED-on-cut (exact integer arithmetic; the discriminant is asserted
a perfect square at every step).

The mechanism: Thue's bound prices the waste in a curvilinear
triangle between three tangent circles. Equal circles cannot spend
that waste. Unequal circles spend it recursively — each gap gets its
own fitted circle, which makes three smaller gaps, and the residual
area shrinks geometrically while the residual set stays a fractal of
dimension about 1.3. The load-bearing assumption in Cut A was never
"circles"; it was "equal". Remove it and the density limit is 1.

Two builder errors were caught and kept. The first tangency check used
the wrong signed-radius distance for the outer circle, silently
killing every branch that touched the boundary; the density converged
to 0.6206 and the wrong limit was the tell. The second took the first
tangent Descartes root even when it was the already-existing fourth
circle, killing one branch; density capped at 0.749. Both are the same
family: a selection rule reading its own output as the world. The
fixes are in the code with the cases named.

## Cut D — play: headings on Z[w] vs Z[i]

PL headings are (P:Q) pairs. Enumerating lattice directions with norm
at most N: at N = 100 the Eisenstein lattice offers 228 distinct
headings with worst angular gap 5.21 degrees, against 192 headings
and 6.34 degrees for the Gaussian lattice; at N = 200, 432 headings
and 3.67 degrees against 392 and 4.09. The six units of Z[w] give
60-degree rotational symmetry where Z[i] gives 90, and the norm form
a^2 - ab + b^2 represents more integers per shell. Tier:
FORCED-on-cut for the enumeration. The reading for PL-Graphics: an
Eisenstein heading alphabet buys finer angular resolution per norm
budget, at the price of 60-degree-native geometry. Whether that
trade is worth it depends on what the headings are for; the numbers
are on the table.

## Bars, restated

- B1 PASS: density pi/(2*sqrt(3)) to float precision with Decimal
  cross-check; kissing number 6 from the norm form; norm-3 shell 6.
- B2 PASS: 25 checker-verified wins over lattice truncation (bar: 3).
- B3 PASS: Apollonian density exceeds 0.9068996821 at generation 3
  (bar: by generation 12), exact integer curvatures throughout.
- B4 plants, run by verify_and_plants.py and cut_a_exact.py: square lattice reads pi/4 through the same path;
  overlap plant refused by the independent checker; shuffled-radii
  plant loses on density at all three tested n.

## What "beat it" turned out to mean

The Eisenstein lattice is unbeatable exactly where its assumptions
hold: equal circles, no boundary. Both assumptions are priced
load-bearers. Add a boundary and the lattice becomes a good seed and
a bad champion — the winners bend around the wall. Drop equality and
the density limit itself moves to 1. The theorem was never a wall
around the lattice; it was a price tag on the assumptions. That is
the fun of playing next to a theorem: it tells you precisely which
wall to lean on.

Files: `cut_a_exact.py`, `cut_b_pack.py`, `checker.py`,
`verify_and_plants.py`, `cut_c_apollonian.py`, `cut_d_headings.py`,
results JSONs, renders in `shots/`. Published optima source:
Packomania, "The best known packings of equal circles in a circle",
https://www.packomania.com/cci/cci.html (read 2026-12-17).

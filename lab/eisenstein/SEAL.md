# SEAL — Eisenstein lattice circle packing (2026-12-17)

James's charge: "Eisenstein lattice for packing circles. In your lab.
See if you can beat it. Rigor before starting. Play with that have fun
and learn as you go."

"Beat it" means different things on different cuts, so the cuts are
named before any run.

## V / G / theta
- V: exact rationals and surds where the cut allows (Eisenstein integers
  Z[w], w = e^{2pi i/3}, norm N(a+bw) = a^2 - ab + b^2); float64 only
  where the cut is numerical optimization, with an independent checker.
- G: lattice cell geometry (Cut A); basin-hopping / annealing over
  centre positions with penalty, seeded from lattice truncations (Cut B);
  Descartes circle theorem recursion on integer curvatures (Cut C);
  heading enumeration on Z[w] vs Z[i] (Cut D).
- theta: refuse any packing with overlap > 1e-9 (Cut B checker is
  written separately from the optimizer and recomputes the enclosing
  radius from positions alone); refuse density claims from a cut that
  does not name its container; both-refuse is no-reading.

## The cuts
- Cut A: equal circles, infinite plane, asymptotic density.
  Eisenstein (triangular) lattice density pi/(2*sqrt(3)) =
  0.9068996821171089... Thue's theorem: no equal-circle packing beats
  it. On this cut "beat it" is impossible BY THEOREM. Honest work:
  verify density exactly, derive kissing number 6 from the norm form,
  price what Thue's proof rests on (local bound via Delaunay
  triangulation; proof sketched, not formalized here — tier says so).
- Cut B: equal circles, FINITE container: n unit circles (radius 1) in
  the smallest enclosing circle, n = 2..30. Lattice truncations are
  not optimal for many n. Compute lattice-truncation enclosing radii
  (three centerings), then optimize (seeded from lattice) for smaller
  enclosing radius. Compare with published optima (Packomania) where
  available, tiered STIPULATED; our wins EMPIRICAL via checker.
- Cut C: UNEQUAL circles. Integral Apollonian gasket from curvatures
  (-1, 2, 2, 3), Descartes recursion, exact integer curvatures.
  Finite-depth density (sum of 1/k^2 over generated inner circles,
  outer radius 1) vs the Eisenstein density. Show where the
  equal-circle assumption was the load-bearing wall.
- Cut D (play): headings on Eisenstein vs Gaussian integers. PL
  headings are (P:Q) pairs; on Z[w] there are 6 units and the norm is
  multiplicative. Enumerate headings with norm <= 100 on both lattices,
  exact angle sets, compare worst angular gap. One small exact
  computation, either way it lands.

## Sealed bars
- B1: Eisenstein density from lattice cell area equals pi/(2*sqrt(3))
  to 15 digits; kissing number from the norm form is exactly 6
  (count of units / norm-1 elements), and norm-3 shell count is 6.
- B2: Cut B optimizer beats the best lattice truncation on at least 3
  values of n in 2..30: strictly smaller enclosing radius (by > 1e-6),
  zero overlaps to 1e-9 under the independent checker.
- B3: Apollonian finite-depth density exceeds 0.9068996821 at some
  generation depth <= 12, curvatures exact integers throughout.
- B4 (plants): (a) square-lattice density by the same code path reads
  pi/4 = 0.7853981634 to 10 digits; (b) a plant optimizer run with
  overlaps permitted produces a "better" radius that the independent
  checker must REFUSE; (c) shuffled-radius plant (radii permuted among
  Cut B winners, then re-checked as unequal packing) must not beat the
  equal-circle Cut B radii on the density reading.

## Tiers
- Cut A optimality: FORCED-on-cut (Thue's theorem; proof sketched, not
  formalized in this lab — the sketch's load-bearing step is named).
- Cut B wins: EMPIRICAL (optimizer + independent checker; global
  optimality not claimed — matching published optima is the witness).
- Published optima: STIPULATED with source.
- Cut C density growth: FORCED-on-cut (exact integer arithmetic).
- Cut D: FORCED-on-cut for the enumeration; interpretation EMPIRICAL.

## Falsifiers
- B1 fails if cell-area density differs from pi/(2*sqrt(3)) beyond
  1e-15 relative, or norm-1 count != 6.
- B2 fails if fewer than 3 n beat lattice under the checker.
- B3 fails if density at depth 12 <= 0.9068996821.
- Any plant not flipping kills the corresponding claim's tier.

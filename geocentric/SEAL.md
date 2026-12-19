# SEAL — geocentric over-engineering (sealed before fitting, 2026-12-17)

V: geocentric apparent directions of Mercury..Saturn (unit vectors, ecliptic J2000-ish frame)
G: epicycle sums (complex exponentials in the ecliptic plane + height terms); heliocentric Kepler as truth generator
θ: fit window years 0-20, test window years 20-40 (restated with case: 5y window cannot Rayleigh-resolve Jupiter/Saturn fundamentals) (held out); daily samples

Truth cut (declared): Keplerian elements (JPL approximate, Standish 1992,
Table 1, J2000 epoch, no secular rates beyond mean longitude motion),
two-body Kepler propagation. This is a model of the sky, not the sky:
perturbations, light-time, aberration, precession excluded by declaration.

Bars (each with a plant that must flip):
- B1: rung1 test RMS < rung0 test RMS for every planet. Plant: swap rung labels.
- B2: Fourier tower test RMS decreases with tower size until a saturation
  floor; floor reported per planet. Plant: shuffled-time fit must NOT beat
  the real fit at equal parameter count.
- B3: removing the largest epicycle degrades test RMS by >= the priced
  amount (recomputed). Plant: removing the smallest epicycle degrades less.
- B4 (wild rung): greedy frequency auction reaches 1 arcmin test RMS with
  <= Fourier-lattice parameters, per planet where Fourier reaches it.
  Falsifier: any planet where auction needs more.
- B5 (identity): circular-coplanar geocentric position equals the 2-circle
  sum exactly (residual < 1e-12 AU). FORCED-on-cut arithmetic identity.
- B6 (debt): heliocentric Kepler (6 params/planet) reaches the truth cut's
  floor (0 by construction — priced as such, never as sky truth);
  geocentric params-to-1-arcmin and params-to-10-arcsec reported per planet.

Tiers: B5 FORCED-on-cut; B1–B4, B6 EMPIRICAL on this truth cut.

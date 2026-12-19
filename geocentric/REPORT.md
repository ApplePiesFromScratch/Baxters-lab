# Geocentric, Over-Engineered — the debt ledger

James's brief (2026-12-17): jerry-rig the geocentric model to predict as
well as possible, invent the math needed, then show the engineering as
engineering — what a genuinely wrong model can achieve when the cost of
the initial distinction is removed and the debt is paid with more math.

## The cut (procedure behind every number below)

Truth procedure: two-body Kepler propagation from JPL approximate elements
(Standish 1992, Table 1, J2000 epoch) for Mercury..Saturn and Earth;
geocentric apparent direction = planet position minus Earth position.
Declared exclusions: perturbations, light-time, aberration, precession.
Fit procedure: least squares on daily samples, years 0–20; every error
below is read on the held-out window, years 20–40. Error procedure: RMS
and max of the angle between predicted and truth unit vectors, in arcmin.
Parameter procedure: each circle costs 3 (radius, phase, rate); rates are
fixed at sidereal values during fitting but still counted, because a
geocentric astronomer has to buy them too. Seal: SEAL.md, written before
fitting; bars B1–B6 with plants. Checker: check_geo.py, run from the
geocentric directory and from /tmp with the same verdict.

Window restatement, with its case: the first seal used a 5-year fit
window; Jupiter (11.9y period) and Saturn (29.4y) fundamentals are
sub-Rayleigh against a constant on that window and tower test RMS
exploded past 5000 arcmin. The window was extended to 20/20 years and
the bar left unmoved. Observing time is part of the debt: a geocentric
astronomer pays for Saturn's epicycles with decades of records before
the first fit can even resolve the planet's own motion.

## The ladder (test RMS, arcmin; EMPIRICAL on this truth cut)

| planet | rung0 deferent | rung1 +epicycle | rung2 +eccentric | tower K=3 | tower K=8 |
|---|---|---|---|---|---|
| Mercury | 5417.0 | 261.98 | 17.80 | 2.871 | 0.0014 |
| Venus | 4581.6 | 81.30 | 2.404 | 0.0058 | <0.0001 |
| Mars | 1778.9 | 610.35 | 9.950 | 0.9458 | <0.0001 |
| Jupiter | 526.3 | 241.69 | 1.958 | 0.0969 | <0.0001 |
| Saturn | 422.0 | 339.10 | 2.342 | 1.1066 | 0.0001 |

Rung 1 is Ptolemy's move and it buys the most per parameter of any rung:
one epicycle per planet cuts Mercury's error twenty-fold. Rung 2 (the
eccentric/equant correction, harmonics at 2ω) buys another order of
magnitude. After that the tower grinds: each lattice shell buys roughly
a factor of three to ten, and the floor on this cut is the float64 noise
of the truth generator itself — the tower reaches it at K=5–8, which is
the priced meaning of "saturation" here: the geocentric model can be
made arbitrarily accurate on a Keplerian sky, because the apparent
motion is quasiperiodic in two base frequencies and epicycles are its
Fourier series. The model is wrong; the series converges anyway. That
convergence is FORCED-on-cut (quasiperiodic functions have Fourier
representations); the rates in the table are EMPIRICAL.

Identity check (B5, FORCED-on-cut): for circular coplanar orbits the
geocentric position is exactly two circles — planet orbit minus Earth
orbit — residual 2.7e-15 AU. Ptolemy's deferent-plus-epicycle is not an
approximation of that case; it is that case, read from the wrong centre.
Every rung above 1 is payment for eccentricity and inclination, billed
per planet, forever.

## The debt ledger (parameters to reach a threshold, test window)

| planet | Fourier to 1′ | Fourier to 10″ | auction to 1′ | auction to 10″ | heliocentric Kepler |
|---|---|---|---|---|---|
| Mercury | 403 | 603 | 38 | 58 | 6 |
| Venus | 123 | 243 | 28 | 33 | 6 |
| Mars | 243 | 403 | 33 | 43 | 6 |
| Jupiter | 243 | 243 | 28 | 33 | 6 |
| Saturn | 403 | 403 | never (stalls 3.86′) | never | 6 |

The heliocentric figure needs its procedure named: the truth generator
is heliocentric Kepler, so 6 parameters reproduce it exactly by
construction. The comparison that survives that caveat is the shape of
the geocentric column: one arcminute costs 123–403 parameters of tower
per planet, and the bill scales with eccentricity (Mercury, e=0.206,
pays most) — the debt is interest on the initial distinction, charged
per planet, with no principal ever repaid. Moving the centre pays once:
the same readings, a bill of 6. This is the StmtPrice shape at
civilisational scale — statement-match across both models, proof-match
refused, bills differing by two orders of magnitude.

## The wild rung (B4: falsifier fired, mechanism priced)

The greedy frequency auction (orthogonal matching pursuit: buy the
frequency most correlated with the train residual, refit exactly) reaches
1 arcmin with 28–38 parameters on four planets — roughly ten times
cheaper than the Fourier lattice, because it buys only the harmonics
eccentricity actually excites. On Saturn it stalls at 3.86 arcmin and
never reaches 1 arcmin in 60 purchases: greedy buys cluster into
near-degenerate frequencies around Saturn's sub-Rayleigh fundamental,
train residual falls, test error does not. The bar written in SEAL.md before fitting (auction no more expensive
than Fourier on every planet, read by check_geo.py against
results.json) therefore FAILS, and the failure is the finding: debt-financing works until the fundamental
itself is barely resolvable, at which point greedy financing buys the
wrong paper. A RATE-style (value, rate) epicycle — each circle carrying
its own rate correction — is the named next instrument for the Saturn
case; OPEN.

## Plants (each flipped under check_geo.py, read against results.json)

Shuffled-time fits at K=3 read 5735–6591 arcmin against real fits of
0.0058–2.87 arcmin: the tower is reading structure, not noise capacity.
Removing the largest epicycle at K=3 degrades test RMS to 4629–6123
arcmin; removing the smallest leaves it unchanged to four decimals. The
priced amounts are in check_geo.py output. One plant caught the builder:
the first auction selected frequencies by test error (leakage); it was
rewritten to select on train correlation only, and the Saturn stall
above is read under the honest procedure.

## The 3D model

index.html (built by build_page.py from results.json): Earth at centre,
deferent and epicycle rings with spokes, planet tracer leaving its
retrograde loop, rung buttons growing the tower, WebXR button included.
Static renders from the same coefficients: shots/geo_machinery.png and
shots/geo_debt_curve.png. A WebGL screenshot is pending a browser
download approval that timed out during the build; the page itself is
complete and the renders above are drawn from the same results.json coefficients by
a second route (matplotlib), so the machinery shown is the machinery
the least-squares procedure fitted, on that named cut. S12 integration steps are in README.md; vr/ was
not edited.

## Verdict

The geocentric model, over-engineered without mercy, predicts a
Keplerian sky to 10 arcseconds for 243–603 parameters per planet, and
to float noise for about 1400. It never becomes true. The initial
distinction — Earth at the centre — costs nothing to state and
everything to maintain: the debt curve is the price of refusing to move
the centre, itemised. Copernicus did not buy accuracy. He refinanced.

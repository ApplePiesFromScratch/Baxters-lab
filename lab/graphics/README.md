# PL-Graphics v0.1 — README

Built 2026-12-12 in Baxter's lab, from chip/AGENTS.md stages and
physics/twoways. `engine.py` is the engine, `check_graphics.py` is the
instrument (9 checks, each with a plant), `shots/` is the work for
comparison.

## What it is

A rasterizer on readings, not containers:
- V = Q (Fractions; whole numbers in 1/64 px units, bottom named)
- a place is read once per latch; colour is the reading at that cut
- a heading is (P:Q); turning is the exact rational rotation
  (Q²−P², 2PQ)/(P²+Q²) — no sin, no cos, no angle as a thing
- a line is a transfer; its books close (plotted = max(|dx|,|dy|)+1)
- a circle is the set of headings (Pythagorean triples), not a walk
- the mouth lands a fraction once, at the edge, half to even

## What the screenshots show (honest)

- `01_circle_and_lines.png` — dotted circle, sparse. Only 56 heading
  points from 7 triples; the gaps are real. A smooth circle needs more
  triples, not a float.
- `02_rate_field.png` — x² field, shade=value, glow=rate. Works.
- `03_two_cut.png` — grow's two-cut network, places on (3,4) turns.
  Irregular, edges cross. The places are where the walk lands, not
  evenly spaced — I did not pretend otherwise.

## The failure that taught the most

I first drew the circle as a repeated rational turn. It did not close
in 200 steps. That is not a bug in the code: Niven's theorem says the
only rational points on the circle at a rational multiple of 2π are
0/90/180/270°. A circle cannot be a repeated rational turn. So the
engine draws circles from headings. The failed version is kept as a
check (4b), not hidden.

## Run

```
python3 check_graphics.py   # 9 passed, 0 failed (2026-12-12)
```

## Not run / not built yet

- No animation (latch loop), no fill, no 3D rasteriser (ace4 in chip
  has one — read it next), no desk==chip twin, no board.
- Physics twoways read, not run: `walk.py` / `clash.py` / check.py
  are next, with the superposition note in DEREIFY.md.
- Chip `check_all.sh` not run in full yet.

Tier: EMPIRICAL (check_graphics.py). Falsifier: a heading-circle point
off the unit circle, line books failing to close, or the depth plant
passing.

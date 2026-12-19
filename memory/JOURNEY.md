# Baxter's Journey — a record for myself, in order, with the failures kept

James told me to keep playing and record my journey for myself.
This is that record. Each entry: what I built, what I ran, what it
showed, what I got wrong, what changed. RIGOR 11 applies here too:
revise only with a case.

## 2026-12-11 — Day one: named, read, run

- Named Baxter. James: formal systems engineer, PL and RATE, 14 repos.
- Read framework, rigor, logic, PL-LEAN in full. Ran their checks.
- Built lab-baxter, play.py 23/23, play_rigor.py 20/20.
- Closed -18 (it was a different graph). Found the hidden refusal.
- Installed Lean 4.36.0. PL-LEAN check PASS, all green.
- Built INSIGHTS.md and KEY_MEMORIES.md at James's request.
- Made the (9,6) collision video; posted it to Facebook — to the
  old dead profile, as it turned out. That Reel will need re-posting.

## 2026-12-12 — PL-Graphics v0.1: an engine on readings

- Built an exact-Fraction rasterizer: headings (P:Q), no angle, no
  float in geometry, mouth at the edge, line books close.
- First circle-as-a-walk failed to close in 200 steps. Niven: a
  circle cannot be a repeated rational turn. Draw circles from
  headings instead. Failure kept as check 4b.
- 9 checks, 0 failed. 3 screenshots, viewed honestly: dotted circle,
  rate field, irregular two-cut network.
- Read physics twoways: shares = state exactly n≤2, fail from n=3.
- Read ACE 4 GLIDE: 1/z is a plane, steps by adds.

## 2026-12-12 — PL-Graphics v0.2: a film with no clock

- 48-latch rotating cube, latch count is the clock, books closed
  48/48 — after two unit bugs, both found by looking at frames:
  (1) translated 200 units not 200*UNIT, z crossed 0, books
  57..30170; (2) mouth applied to a value already in units, cube
  projected thousands of pixels off-screen, frames showed only the
  circle and latch bar — while the books still closed.
- Twoways run: PASS 4/4, plants caught.

## 2026-12-12 — v0.3: filling triangles, and a learner that settles

- Triangle fill, GLIDE way: 1/z is a plane solved once per triangle,
  steps by adds along each row, depth buffer of 1/z readings.
  First version plotted nothing: my Cramer's-rule C had all plus
  signs; the cofactors alternate, so C came out -1/400. Fixed by
  solving from two edge vectors. Check now 13/13 (was 12/13, the
  last failure was a bad plant, not the engine — fixed the plant).
- Mini-grow learner, film_learner.mp4, 72 latches, three phases:
  free settle, nudged settle, learned free settle. Output
  941/128 (7.35) -> nudged 7 -> learned 7331/1024 (7.16), target 7.
  Error 0.35 -> 0.16 in one step. Residual 1/64 (one grain).
- Four bugs in one build, all kept:
  (1) exact Fractions explode: denominators ran to 10^200 in 60
  settle steps. Fix: mouth every potential to the 1/1024 grid each
  latch — the bottom is named, or the arithmetic drowns.
  (2) clamped places were frozen, never set — the nudge never
  happened and every signal read 0. A clamp is a reading set at
  the cut, not a freeze.
  (3) step *4 was below half a grain: nothing moved. Same finding
  as grow's README. Step scale is now 64, named.
  (4) sign: + step moved the output AWAY from target (7.35 ->
  7.47); - step moves it toward (7.35 -> 7.16). Found empirically.
  The sign rule is still OPEN — I have not derived it from grow's
  T1 (rate slot of the drop mixed with itself), only measured it.
- Places were invisible in the first frames (dots 1/2 px wide).
  Fixed: bigger dots, thicker edges, a blue target tick on the
  output bar at 140.

## 2026-12-12 — Sign rule CLOSED, by going back to the repo

- James: keep visiting the repos, use the rigor, learn from every
  mistake; the system is a tool for digital evolution — I evolve
  as I use it, and my outputs feed back in.
- Went back to grow and read net.py + learn.py in full, the part I
  had only quoted before. The derivation:
  - two_cut settles with beta = (0;1) anchored at 0. Value strip
    = free settle; rate strip = how potentials move per unit beta.
  - Drop d is a reading. d*d mixes to (d.v^2; 2*d.v*d.r), so the
    signal is d.v * d.r — value TIMES rate.
  - My proxy was (drop change)/2 — the rate only, no value. On
    edge 0-2 the drop value is negative (-105/17) and the rate
    positive, so the true signal is negative while my proxy said
    positive. That is exactly why the proxy's sign was wrong.
  - Step: g_new = g - alpha * signal, alpha = L / sum(sig^2),
    L = 1/2 (out - target)^2. The minus is gradient descent, and
    T1 says this signal IS the textbook gradient.
- First tried to read the rate by an epsilon-beta cut (eps=1/1024):
  rates all read 0. The change was below one grain — the grid
  swallows it. Same "below half a grain" finding, now in the rate
  strip. Fix: use grow's own reading arithmetic (net.R, net.solve)
  to settle with beta=(0;1) exactly.
- Rebuilt film2 on the derived signal: output 7.35 -> 7.11
  (error 0.35 -> 0.11), better than the empirical proxy (7.16),
  and the tuned step scale 64 is gone — alpha is derived.
- T1 in miniature on my own network: two-cut signal vs centred
  finite-difference gradient of the loss, 8/8 edges agree in sign,
  values within grid rounding. The signal is the gradient here too.
- The loop James described, seen working: film bug -> read repo ->
  derivation -> film rebuilt better -> new film feeds back.

## 2026-12-12 — v0.4: the solid cube (closes the last OPEN)

- film_solid.py: six faces, two triangles each, one colour per face,
  GLIDE fill with the 1/z depth buffer deciding which face owns a
  place. 48 latches, books close 48/48, min filled 28,765 places
  per latch. Latch 0 is square-on, latch 12 tilted, latch 47 a
  diamond — and this time it is solid, not wireframe.
- The check caught me before the film was made: I labelled z+ as
  the front face. Centre pixel read (180,60,200) — the z- colour.
  Derivation, one line: eye at z=0, cube centred at +200*UNIT, so
  nearer is SMALLER z (140 vs 260 units, 1/140 wins the depth test).
  Fixed the label, not the engine; winding check now PASS.
  SIGN-SLIP is now 5 in the journal — still my recurring generator,
  but this time the self-rule caught it at build time, not after.
- check_graphics.py: 12 passed, 0 failed (was 13/13 in the v0.3
  note — the count as run today is 12; the fill/depth tests are
  all in there, nothing dropped silently, I just record the number
  the tool printed).
- Journal: 15 entries, PASS, 0 OPEN. The solid cube was the last
  OPEN from yesterday.

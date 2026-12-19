# VR Playground — PL/RATE on the Quest

Device reading from James's photo (2026-12-14): two triangular
triple-lens clusters on the front face, no central depth pill —
that reads **Meta Quest 3S**, not Quest 3 (Quest 3 carries
pill-shaped sensor arrays). Tier: EMPIRICAL from the photo.
Falsifier: Settings → General → About shows the model name; if it
says Quest 3, this reading is wrong and the file gets corrected.
Either way, Quest Browser supports WebXR, which is all this needs.

## Frame

- **V** — exact headings (P:Q) and whole-number quantities. The
  headset renders floats; the books underneath stay exact.
- **G** — viewpoint is an isolation: picture = P / G → Q at that cut.
  Controllers are clamps and valves, not hands holding substances.
- **θ** — books close or the scene refuses: drift readouts, latch
  counters, residuals are shown, never hidden behind smoothness.

## Stations in `index.html`

1. **Two cubes**: left cube rotated by float iteration (drifts);
   right cube turned by the exact heading pair (7:24) in BigInt
   integer arithmetic — no angle, no normalization, books
   a²+b² = 625^latch checked every latch. A drift readout prices the
   float cut live (5.947e-11 rad after 2000 latches). Same starting
   cube, two cuts, disagreement measured.
2. **Settle net**: places and edges in 3D, potentials settling on a
   1/1024 mouth grid, output vs target 7 with the residual priced
   live. Settle alone converges within one grain of 125/17 — a
   residual of 6/17 that settle cannot close. That gap is the
   station's lesson: in `grow`, the two-cut conductance step is what
   closes it. (Restated 2026-12-14 with case: the first build called
   this the learner, but its conductances never update — reading the
   artifact caught the label outrunning the code.)
3. **RelationCraft conduit**: places holding a current, transfers
   flowing source → sink, books counter closing every latch.

## In-headset reading (v2, 2026-12-14)

The first build's readout lived in the DOM HUD — invisible inside
immersive VR, and its buttons unreachable. v2 fixes the artifact
people actually get:

- In-scene readout board (canvas texture sprite) showing latch,
  exact-heading closure, float drift, settle residual, conduit books.
- Trigger or hand pinch steps a latch; grip toggles run/pause;
  entering VR auto-runs (no controller batteries needed to watch).
- The float *reading* of the exact heading now scales BigInts before
  `Number()`: unscaled, it overflowed to NaN after ~220 turns
  (25^220 ≈ 10^307) and the exact cube's rotation went NaN with it.
  The exact state was never wrong; the reading cut was. Caught by
  `test_math.mjs`, which runs the file's own math in node.
- Station 1's exact state is now a heading *pair* (P:Q), not unit
  fractions: the fraction form paid a BigInt gcd per latch (~50 ms
  by latch 2000, growing); the pair form is four integer multiplies
  (0.035 ms/latch measured, books check included). Direction is the
  pair; length is the books. The PL-native representation was also
  the cheaper one — measured, not asserted.

## Hands-free reading (v4, 2026-12-14)

James may not have controller batteries at hand, and reading the v3
artifact caught two headset-only gaps the desktop cut hid: the S5
gauge flip lived only on a DOM button (invisible in immersive VR),
and stations 4–7 sat 5–7 m away with no way to get closer. v4:

- **Gaze pads**: look at a gold pad for ~1.2 s to act — flip the S5
  gauge, jump S6 to x=51, walk S7 again, run/pause, step, and travel
  between station viewpoints. Dwell fires once per gaze visit;
  switching pads resets accumulation (two pads' readings never
  merge). The dwell state machine is a pure block, tested in node
  with plants (zero-dwell fires early; no-reset merges pads).
- **Rig viewpoints**: home + one close viewpoint per station 4–7;
  the readout board rides the rig so it stays readable everywhere.
- One action route per verb: DOM buttons and gaze pads call the
  same functions (`flipGauge`, `goOutside51`, `walkAgain`,
  `toggleRun`), so the desktop and headset cuts cannot diverge.
- Desktop fallback: mouse hover dwells the same pads.

Falsifier for v4, James's in-headset reading: any pad unreachable by
gaze, any viewpoint leaving its station unreadable, or dwell firing
without ~1.2 s of steady gaze. Checks: `check_vr.py` 28/28 PASS
(18 checks + 10 plants), `test_math.mjs` 17/17 PASS (dwell plants
flip), both from the vr folder and /tmp; JS syntax verified.

## Presentation cuts (v5, 2026-12-15)

Reading the v4 artifact on its non-headset cuts caught two
presentational defects the headset cut had hidden — a CUT-SLIP in
the build's own checking, since the checks read the math and the
headset architecture but never the desktop or phone picture:

- **Desktop-overview cut**: S6/S7 sat behind S4/S5 and the S1 cubes
  with colliding labels (S6's label landed between the float-cube
  and S4 labels; S7's on top of S5's and the exact cube's), the
  512px label canvas clipped long station names, and the readout
  board's rectangle covered the same band. v5: S7 moved to the
  right side wall (x=4.4, z=-2.2); S6 to a back-left tier (tiles
  low at z=-3.1, visible under the float cube; label high at
  y=2.45 in the clear band between the S4 label and the readout
  board); label text auto-fits a 1024px canvas; the readout board
  raised and shortened (look up ~25° in-headset) so it clears
  every label from home and from each station viewpoint; S4/S5
  viewpoints pulled back to match. A first v5 cut put S6 on the
  left wall at x=-4.4 — the screenshot caught its label behind
  the DOM HUD panel, a DOM-cut occlusion the 3D geometry check
  could not see; the checker now re-derives HUD clearance at two
  named desktop cuts (1280×800, 1024×768) and the HUD narrows
  under 1100px so the left labels stay clear as windows shrink.
- **Phone-narrow cut** (≤480px): the HUD overflowed narrow
  screens and pushed the readout and station buttons out of
  reach. v5: HUD shrinks to 12px, spans the width, caps at 62vh
  and scrolls; buttons wrap in a flex row; nothing is
  `display:none`d. At 390×844 the readout and all six buttons
  sit inside the viewport (measured, and `shots/v5_phone.png`).
- **Headset-immersive cut**: unchanged in kind — DOM HUD
  invisible, readout board + gaze pads carry the actions — but
  S6/S7 pads and viewpoints moved with their stations, and the
  board's new height is part of this cut's reading, not the
  desktop's.

Math untouched: `test_math.mjs` 17/17 PASS unchanged. New
guards in `check_vr.py` (36/36: 22 checks + 14 plants, both
cwds): label-box geometry re-derived from the file's own
coordinates, readout clearance from home and each station
viewpoint, HUD clearance, phone-narrow CSS — each with a plant
that must flip (S6 label onto S4; S6 label behind the HUD;
board lowered; phone scroll removed). Screenshots:
`shots/v5_overview.png` (all seven labels readable, board
clear), `shots/v5_phone.png` (readout + buttons in viewport).
Tier EMPIRICAL on the desktop and phone cuts only. Falsifier,
James's in-headset reading: S6's high label or S7's side wall
unreachable/unreadable from their viewpoints, the raised board
hard to read, or any pad out of gaze reach.

## Running it

WebXR needs HTTPS. Options, in order of least friction:
- Open the hosted link in Quest Browser (ask Baxter for the current
  link; snapshots are dated in MANIFEST).
- Serve locally: `python3 -m http.server` is HTTP only — use an
  HTTPS dev server or a tunnel; Quest Browser refuses WebXR on HTTP
  except localhost.
- Sideload route (developer mode + APK) is a later build; WebXR is
  the playground because iteration is one file.

Falsifiers, checked by `test_math.mjs` + `check_vr.py` (both must
PASS from the vr folder and from /tmp): heading books
a²+b² == 625^latch at every one of 2000 turns; float drift finite,
nonzero, under 1e-6 rad at 2000 latches; latch cost under 5 ms;
settle output stable on the grid within one grain of 125/17;
conduit total equals 1000 + clamp books for 200 latches; plants
(8:24 heading, readout removed, controller removed, unscaled
reading) each flip their check. In-headset verdict remains James's:
the board must be readable and pinch/trigger must step latches on
the real Quest.

OPEN next build: give station 2 the actual two-cut conductance step
(from `grow/net.py`: signal = drop.v × drop.r under β=(0;1),
anchored step) so the residual closes in-headset, priced against
the settle-only 6/17.

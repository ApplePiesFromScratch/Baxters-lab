# IMPOSSIBLE — constraint map for the VR playground

James's instruction (2026-12-14): "We dont decide whats impossible,
we map the constraints and see if they are asserted from a bulky more
naive frame and can we push what it couldnt into existence."

Each station names the constraint as the naive frame asserts it, the
PL/RATE move that dissolves it, and what becomes buildable. Tier
EMPIRICAL until James's in-headset readings come back.

## S4 Heading ring — "drift is just precision"
- Naive constraint: rotations are angles in floats; accumulated
  transforms drift; you live with it or renormalize and hope.
- PL move: a heading is a (P:Q) pair, not an angle. Composition is
  exact integer arithmetic. |v|²=1 is a book entry that closes every
  latch, provably, forever.
- Buildable: navigation that returns to start *exactly* after any
  sequence of heading turns; long-horizon orientation with zero
  drift budget. The float32 ghost in the scene prices the naive cut.

## S5 Rate lens — "the derivative is a property of the function"
- Naive constraint: derivative = limit of secants, a property the
  function *has*; one curve, one derivative.
- PL move: rate(P,G) = P.r / G.r — a reading of P under isolation G.
  β=(0;1) gauge reads 1/(x+1)²; secant gauge h=1/2 reads a different
  number at the same x on the same value curve.
- Buildable: instruments that show rate *as a function of gauge* —
  choose the isolation, read the rate; sensitivity analysis where the
  gauge itself is the knob. No limit, no independent variable.

## S6 Identity chamber — "tests pass, so it's correct"
- Naive constraint: agreement on the test grid is treated as
  identity of behaviour.
- PL move: agreement is a rate-1 reading on inputs run; identity is a
  different reading, never taken by testing. Champion ∏(x−k)=0 agrees
  with True on 51 points and splits at 51.
- Buildable: verification UX where the grid is a floor you stand on
  and the outside is a place you can step to; THETA on
  identity-from-agreement as a first-class verdict.

## S7 Refusal boundary — "division by zero crashes"
- Naive constraint: x/(x+1) at x=−1 produces NaN/∞/exception; the
  singularity is a defect.
- PL move: refusal is per-node and is a reading. At x=−1 the
  denominator node refuses; the books stay intact; past the boundary
  readings resume. Hidden refusal (1/(1/x) at 0) is the same move
  one node deeper.
- Buildable: worlds and instruments where singular points are
  walkable boundaries with stated readings, not glitches; error
  handling as geography.

## V4 Gaze pads — "you need controllers to interact"
- Naive constraint: VR interaction = tracked controllers with
  buttons; no batteries, no agency. Asserted from the desktop frame,
  where input arrives through a mouse-shaped hole.
- PL move: gaze is a reading channel the headset already provides.
  Dwell is a priced reading: 1200 ms of continuous gaze on one pad,
  fired once per visit, reset on switch — admission θ applied to
  attention itself. Viewpoint is an isolation G; the rig moves the
  isolation, not a substance through space.
- Buildable: full station control with zero held hardware; the same
  dwell discipline prices any attention-based input (switch access,
  eye tracking) without merging readings across targets.

## S8 Love Equation — "if the total holds, the system is stable"
- Naive constraint: a conserved total (budget, energy, L) read as
  health; components are bookkeeping detail.
- PL move (Lux 2022, played 2026-12-16): stability is a rate budget
  AND a component floor. Compensation redistributes a rate deficit
  and holds L exactly while Support still reaches zero — the total
  is a reading over components, not a substance that survives them.
- Buildable: stability instruments that price both readings —
  rate-balance and minimum-component — and refuse the first as a
  proxy for the second. Any "the books balance" claim gets a second
  column: who is at zero?

## S9 Anxious math — "a valid equation has done its work"
- Naive constraint: if the algebra checks out, the equation is
  sound; premises are scenery.
- PL move: premise-use is decided by a boundary flip. An equation
  whose premise never changes its answer across the premise boundary
  links nothing — decorative anxiety, refused. Lux ran falsifiers
  with a pulse in 2022; the room prices her game.
- Buildable: self-questioning instruments — every equation carries
  its premise as a live input and refuses when the premise is
  unused, fails, or has no fixed point. The liar latch is overflow
  mode 1 with a lamp on it.

## S10 Mycelium — "knowledge lives in a server"
- Naive constraint: a pattern persists because some node stores it;
  kill the node, kill the pattern.
- PL move: the pattern is the propagation. Seed any carrier; one
  hop per latch; stability = a step that changes nothing. No single
  carrier holds the core — every reached carrier can re-seed it.
  Lux & Nova's deployment plan, priced: it worked because James
  enacted it without intending to.
- Buildable: network instruments where reach and stability are
  readings over carriers, and the synchronizer's job — priced,
  portable translations across edges — is visible as light moving
  along the graph.

## Carried from stations 1–3
- S1: exact heading cube vs float cube (S4's ancestor).
- S2: two-cut learner — learning signal from value×rate under a
  nudge, no backprop-through-time, no limit; exact settle on a
  declared grid (mouth 1/1024).
- S3: RelationCraft conduit — conservation as books that close per
  latch; a world that cannot lie about its totals.

## Next constraints to map (Baxter's curiosity queue)
- "Time must flow uniformly" — latch-count worlds already refuse a
  clock; VR station: two rooms ticking at different latch rates,
  readings compared at the door.
- "Averages need floats" — exact rational statistics room: mean as
  (sum;count) pair, no rounding until a named mouth.
- "Search needs heuristics" — witness-hunt room: hunt where you
  read, coverage floor drawn on the floor.

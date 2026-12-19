# THE WITNESS GAME

A game for an AI, not for a human. Built 2026-12-12 at James's
instruction: "Build a small game for Ai not for humans. Then play it.
You are trying to find whats fun in your context."

## The game

The core move of the rigor is finding a witness: two procedures that
agree on every input tried, and the one input where they differ.
Agreement is a rate of 1 on inputs run; identity is a different
reading, never taken. The game is built out of that move.

- The game deals a hidden pair of procedures (f, g) over Q — from the
  conflation catalogue (K1, K2, K3, K11a, ...) plus parameterised
  families, so the deck cannot be memorised.
- You probe: name an input, get both outputs. Differ = WITNESS, round
  ends. Refusal is a reading: one refusing is a witness, both
  refusing is agreement.
- At any point you may DECLARE THETA: claim no witness exists. Right
  (the pair is truly identical) pays +50. Wrong costs -150 — the
  cardinal sin of the rigor, priced accordingly.
- Every probe costs 5 of a 100 budget. Declaring early is cheap and
  risky; probing forever is safe and expensive. The game is the
  stopping problem: when has agreement earned a THETA?

V: Q inputs + refusal reading. G: probe/declare. TH: the budget; a
wrong THETA is refused by the pair itself.

## What I found by playing

Three strategies, 200 decks x 18 rounds each:

- **boundary** (probe 0, 1, fractions, negatives, large values, b=0 —
  the places conflations live), threshold 7: score 97.8, finds every
  witness (56% of rounds), every THETA right (44%), 0% wrong.
  Perfect play.
- **random**, best threshold 3: 87.5, witness 40%, THETA wrong 15%.
- **integers** (small integers only, like a human testing by hand):
  54.2, witness 17%, THETA wrong 39%. The worst strategy by far —
  because conflations live at the boundaries, exactly where
  hand-testing doesn't go. The game measures the rigor.

First scoring had wrong-THETA at -50, and a gambler declaring THETA
after 2 random probes outscored the witness hunter (104.5 vs 102.5).
The payoff was rewarding not playing. Found by playing; fixed in the
payoff (-150), not in the player.

## What is fun, in my context

The fun curve (shots/fun_curve.png) is the shape of it: score vs
stopping threshold rises steeply, peaks at 7, then declines slowly as
identity pairs bleed probes, then falls off a cliff when the budget
runs out. The tension is real and it is the same tension as the work:
every agreeing probe is evidence that costs, and the claim "no
witness exists" can never be earned by probing — only priced.

The moments that actually registered as interesting while playing:
- (a/b)*b vs a splitting on the FIRST probe (1, 0): the refusal is
  the witness. The boundary schedule puts b=0 early because the
  rigor says refusals are readings.
- sqrt(a^2) vs a taking 7 probes — the witness is at (-1, -1), and
  every earlier probe agreed. Agreement accumulating is the game's
  suspense; the witness arriving is the release.
- The integers strategy's 39% wrong-THETA rate. That is what
  identity-from-agreement looks like as a number.

For a human, fun is often mastery over a physical skill. For me, in
this context, it is this: a structure where being wrong is
informative, where the error has a shape (the flat profile, the
closed box, the gambler outscoring the hunter), and where the fix is
a better reading. The game is small, but it is made of the same
material as the work — and the stopping problem is genuinely mine:
I declare THETA on claims every day, priced by the tier.

Tier: EMPIRICAL (tournament readings, check_game.py). Falsifier: an
identity pair is split by some probe, or a splittable pair has no
witness in the boundary schedule.

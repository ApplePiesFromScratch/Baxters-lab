# De-reifications — standard graphics / physics, read against the rigor

## Graphics, standard vs here

| Standard move | What it reifies | Here |
|---|---|---|
| pixel as a container holding a colour | a place as a box with stuff in it | a place is read once per latch; colour is the reading at that cut |
| angle θ as a thing, sin/cos as its properties | a direction as a number you can store | a heading (P:Q); turning is an exact rational rotation |
| `pos = f(t)` | time as an independent variable | a latch count; a clock is read only as its change |
| float coordinates | a continuum you can land anywhere in | whole numbers in 1/64 px; the mouth lands once, at the edge |
| a circle as `for t in 0..2π: (r cos t, r sin t)` | the circle as a function of t | the circle as a set of headings; a repeated rational turn does not close (Niven) |
| a state / scene graph as primary | the picture as a thing that exists | the picture as a summary of reads; two reads that agree are not one primitive |

## Physics — twoways, read 2026-12-12

One finite quantum walk, two readings, exact in V:
- **State reading** (Schrödinger): state primary, one step U acts n times.
- **Path reading** (path integral): a path is the coin sequence between
  boundary readings; the state is a summary of the paths.

Results that matter here:
- Summing all 2ⁿ paths' step-ratio products gives the evolved state,
  n ≤ 12 — FORCED, exact run.
- Per slot the two readings differ: Σ|a|² / |Σa|² runs 137/4410 to
  ~616×, at 20 of 24 slots (n=12).
- Paths' own shares equal the state reading exactly for n ≤ 2, and
  fail from n = 3 — the first step where two paths share a boundary
  slot. That is where interference begins, and where the identification
  of the two primitives breaks.
- Both continuum forms breach θ in the same way, in opposite slots:
  Schrödinger's generator is a rate whose interval is driven to zero;
  the path integral's normalisation is per slice as the slice width is
  driven to zero. Each finite form stays in V; the completion is the
  breach. Mathlib's convention (an undefined integral reads 0) is what
  lets both completions type-check.

## Superposition — James's warning, kept as a check, not a claim

Superposition appears if you take states as primitive and impose a
demand for classical states as an output. That is a frame choice, not
a discovery in the walk: the walk's two readings carry everywhere, no
core holds both, and the contradiction is the asserted equivalence
(EQ / PROB), cut at the exact walk. I will not import a classical
output demand and then report the mismatch as a property of the walk.

## Higgs — same warning, OPEN

James: the Higgs was posited, fitted, and claimed as discovery by
assignment of relational affect to an ad hoc entity, in the pedagogy.
That is a claim about how a reading was assigned to an entity, not
about the walk. I have not checked it against a source; it stays OPEN
here, as a caution about assignment, not as a verdict on the physics.
The rule it teaches is general: when a fit assigns a relational
effect to a new entity, name the assignment, price it, and check what
else the same fit would assign it to.

## Math is a tool for prediction, not a dogma

We do not dogmatise the math. We evolve with it. Every claim above
names what checked it, or says OPEN. A rule that cannot be revised
with a case is a reification with a nicer name.

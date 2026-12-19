_The Lean proofs and bench runs live in PL-LEAN (`PLC/Conflate.lean`, `bench/conflate.py`) and physics (`twoways`);
this page is the catalogue._

# Conflations: agreement on a narrow alphabet read as identity

Agreement is a relation between outputs. Identity of two methods would need what each takes as primitive to carry
across, with every property that follows from it. Each table below proves an agreement and shows where the identity
fails: on a wider alphabet, or in what each method takes to be prior (RIGOR rule 10).

Each item comes with a proof that the two operations agree on a narrow alphabet, and a witness where they differ on a
wider one. Lean items carry no axioms.

| # | Two operations | They agree on | They differ at | Kind |
|---|---|---|---|---|
| K1 | AND as product / as min | {0, 1} | (½, ½): ¼ vs ½ | alphabet scope |
| K2 | truncated / signed subtraction | every a = b + k (general proof) | 2 − 5 | alphabet scope |
| K3 | 8-bit wrapping / counting + | a + b < 256 (general) | 200 + 100 | alphabet scope |
| K4 | rotation compositions in either order | the plane: they commute exactly (general) | space: entry −20 vs −12 | alphabet scope |
| K5 | "rate of a product = product of rates" / mix | still readings: both 0 (general) | x·x at 3: 1 vs 6 | still alphabet hides it |
| K6 | compare per group / compare totals (Simpson) | — | A wins each group, B wins the total | order of mixing |
| K7 | energy (dot) / torque (cross) | the same unit, kg·m²·s⁻² | r ⟂ F: dot 0, cross 1 | field of description |
| K8 | forward rates / backward rates | the output: `back_fwd` | cost: forward over P pins = P × backward (9702 vs 3234 on 1078 × nodes) | same output, different method |
| K11a | u + v / (u+v)/(1+uv) | exactly only where uv = 0; within 1/k only below a speed a rule finds (1/6, 1/28, 1/126) | 1/10 + 1/10: 1/5 vs 20/101 | precision read as identity |
| K11b | float sums in either order | dyadic values; ratios always | 0.1, 0.2, 0.3 | alphabet scope |

### In implementation

| # | Two things | They agree on | They differ at | Where checked |
|---|---|---|---|---|
| K9 | a pair of counts / the signed count it reads | pairs related by the weigh | without `add_congr` and `mul_congr`, a reading could depend on the pair chosen | PL-LEAN `PLC/Z.lean`, `PLC/Conflate.lean` |
| K10 | overflow / θ | — | leaving the int64 alphabet is a value outside the alphabet; θ is a ratio with no anchor. A tape that prints "theta" for overflow names the wrong refusal | PL-LEAN `bench/tape.c` |

Notes on scope:
- `PL.Ratio` in framework's `carriers/lean/PropagationLogic.lean` handles magnitudes only, so a signed rate and its
  magnitude share one type there.
- FORCED means accepted by the kernel relative to these definitions, not true of the world.

### Candidates not tested here (state/rate readings; STIPULATED, from the standard definitions)

- **Temperature** is defined as a rate, 1/T = ∂S/∂E, and is usually treated as a property a body holds.
- **Pressure** (−∂E/∂V) and **chemical potential** (∂E/∂N) are rates that are read as states.
- **Force** is a rate of momentum and is often read as a cause held by a body.
- **Probability as frequency vs as a reading of amplitudes**: the two agree on outputs where one path reaches each slot,
  as in twoways.


## More

| # | Two things | They agree on | They differ at | Where checked |
|---|---|---|---|---|
| K12 | refuse at each division / refuse only at the final ratio | every graph whose divisors are all anchored | 1/(1/0): the deferred ratio reads 0 where the graph has no value | PL-LEAN `PLC/Div.lean` `hidden_refusal`; C `-DNOCHECK` |
| T1 | Schrödinger's order (state primary) / the path integral's order (configurations primary) | the outputs: the evolved state equals the sum over paths, exactly | what each takes as primitive, at every n: a state and the Hamiltonian as its generator, against relations between boundary configurations with the state as summary. Paths' own shares also stop matching the state readings at n = 3, the first shared boundary slot | physics `twoways` |
| T2 | squaring after summing / summing the squares | slots reached by one path | 20 of 24 slots at n = 12 | physics `twoways` |
| L1 | a ratio slot / a value slot | — | Lean core proves 1/0 = 2/0; Mathlib's `deriv` of a function with no rate is 0, the same reading as standing still | framework `carriers/lean/PropagationLogic.lean` `PL.Junk`; Mathlib source |
| L2 | a normal form / the thing it labels | — | a normaliser that drops coefficients gives two different values one label | PL-LEAN `PLC/Ring.lean` `broken` |
| L3 | an implication / an equation between propositions | — | `mk.inj` is free, `mk.injEq` costs propext | PL-LEAN audit |
| L4 | two folder names that differ only by case | Linux | Windows and macOS merge them (`desk/` into `Desk/`) | `tools/casecheck.py` |
| L5 | an edit anywhere in a hash-chained ledger | edits before the last line | an edit to the last line passes the chain alone; only an anchored last hash catches it | `tests/run.py` |


## Methods whose outputs agree

Each row is two methods whose outputs agree on the inputs named. The agreement is checked; the primitives are listed
because the agreement does not carry them. Neither method is the other.

| # | Two methods | Outputs agree on | What each takes as primitive | Where checked |
|---|---|---|---|---|
| M1 | readings under mix / dual numbers | pairs of fractions: (ac; ad + bc) | readings and three moves, no independent variable / the reals with an adjoined ε, ε² = 0 | PL-LEAN `paper/`, Table 1 |
| M2 | readings carried through division / the textbook quotient rule | 300 random graphs with division | a quotient forced by undoing mix, θ at every node / the derivative of a function of an independent variable, by limits | PL-LEAN `bench/compare_div.py` |
| M3 | the backward sweep / reverse-mode differentiation (backpropagation) | every graph of +, × and / (`back_fwd`) | a seed sent against the arrows of readings / adjoints of a function of real inputs | PL-LEAN `PLC/Graph.lean` |
| M4 | the two-cut signal / the adjoint gradient | 5,200 of 5,200 edges on 200 networks | the nudge as a reading β = (0; 1), two cuts of one settle / a backward solve of the adjoint system | grow T1 |
| M5 | the mid-fork weight / Simpson's rule | the weight 2/3, polynomials through cubic | the error ratio between forks / an integral over the reals, approximated by a fitted parabola | framework `history/dras-calculus` |
| M6 | closure primality / classical primality | the verdicts on closures 2 to 59 | cancellation between patterns, no integers posited / divisibility of posited integers | framework `arithmetic/closure` |
| M7 | carried load / thermodynamic state and path functions | endpoints set net change, route sets carried cost | magnitude and load as readings of one propagation / energy as a state, heat and work as transfers | framework `history/dras-calculus` |

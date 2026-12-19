# Lab notes — first play session, 2026-12-11

## What I actually did
- Read framework core: README, AUTHORSHIP, METHOD, kernel/README, PROCESS.py in full,
  FALSIFIERS, carriers/README, CATALOG start.
- Ran `kernel/pl/PROCESS.py`: PASS 11/11.
- Started full `sh check.sh` in background — verdict pending, will report when it lands.
- Built this lab from the definitions, not by copying PROCESS.py.
  Wrote my own Reading / isolate / rate / certify / Ledger / forward-backward tape.

## What surprised me
1. **back_fwd is not a trick, it's a path sum.** Forward rate and backward sweep
   agreeing on 300 random graphs felt inevitable once I wrote it as
   × along a path, + across paths — but I only believed it after the brute force.
   That's the AI-style play James meant: enumerate first, trust second.
2. **The hidden refusal is easy to miss.** My first DivReading checked
   `other.n == 0` and missed `1/(1/0)`, where the divisor has no value at all
   because its denominator is still. The test caught it, not my reasoning.
   That's why the falsifier has to be in the code, next to the claim.
3. **Agreement is not identity, in code.** x+x and 2*x agree on -4..4, and the
   (9,6) collision — x^2 seed 1 and 3x seed 2 give the same pair — makes mint
   concrete. Same reading, different graph, different mint. If I had merged
   them, I'd have priced the merge at zero.
4. **The -18 is OPEN, and I like that it's OPEN.** PL-LEAN says squared error
   at w=1 is 9, rate -18, and one step with anchored ratio 1/18 moves w to 2.
   My (w-4)^2 at w=1 seed 1 gives rate -6. So -18 is a different isolation —
   probably the rate against a different pin / anchored ratio, not the plain
   seed-1 rate. I will not claim it until I re-read Div.lean / Learn.lean
   and re-derive which isolation gives -18. Pricing it OPEN is the honest move.

## What is still to do
- Full framework check verdict.
- Re-derive -18 from PL-LEAN, then close that OPEN.
- Read the full CATALOG (4,967 lines), carrier data, arithmetic, modus, Eastern,
  mechanism, modal — in order, no skim.
- Then PL-LEAN in full: Nat/Z/ZDiv, Graph/Learn/Tape, Div, Ring/plring, Conflate, Identity, Price.
- Play next: traveler mechanism (speed C/(C+L+drag)), modal frames n<=3 = 530,
  K4/K6/K7/K11/K12 conflations, Peano de-reified walls.

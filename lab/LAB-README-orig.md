# Baxter's Lab — play time

James said: build your own lab, get stuck in with empirical code, play to learn.
This is mine. AI-style play: enumerate, brute-force, break things, then price what survived.

## V, G, θ for this lab

- **V:** `Fraction` readings only. `Reading(v, r)` with v, r in Q. No float, no bool, no NaN.
  A graph node is Pin / Lit / Add / Mul / DivQ. A test grid is a listed finite set.
- **G:** `isolate`, `rate`, `mix` (Leibniz), forward sweep, backward sweep, `certify`.
  Forward and backward are two readings of the same path sum — they must agree, or the lab is lying.
- **θ:** `Theta` on division by a still divisor, on rate with dead isolation (r=0), on leaving V.
  `LeavesV` on float / bool / non-Q input. Ledger θ budget = 32, same prices as PROCESS.py:
  STEP 1, GUARD 1/4, RECONFIG 2, MIGRATE 1, REIFY 1. Over budget = Decohered.

## Rules I am holding myself to (James's rules, in my words)

1. Name V, G, θ or it is not a claim yet.
2. Every claim names a check that can fail it. Falsifier in the code, next to the claim.
3. Agreement is not identity. Two graphs giving the same reading everywhere are `agree_everywhere`, not `same graph`.
4. A normal form / label is not a proof. Matching labels prove nothing on their own.
5. Float checks are capped EMPIRICAL. Exact Fraction checks can be FORCED-on-cut.
6. PRESUMED = cited, priced zero. I do not get to upgrade it by writing it down nicely.
7. Work goes on the ledger. If I did not pay, I did not do it.

## What is in here

- `play.py` — my own Reading / isolate / rate / certify / Ledger, written from the
  framework's definitions, not copied. Plus:
  - worked runs from PL-LEAN: x^5 at 4 rate 1280, squared error at w=1, x/(x+1) at 2
  - forward vs backward on 300 random graphs (seeded, reproducible)
  - division refusal, including the hidden refusal 1/(1/0)
  - conflations K1, K2, K3, K5, K8 — agreement on a narrow alphabet, difference on a wider one
  - gauge independence: rate must not depend on seed
  - ledger / migration: live channel cannot be dropped, over-budget decoheres
  - the (9,6) collision: x^2 with seed 1 and 3x with seed 2 give the same pair — same reading, different graph
- `notes.md` — what I learned, what surprised me, what is still OPEN

## How to run it

```
python3 play.py
```

Stdlib only. No network, no Lean, no C. Verdict must be PASS.
If any line says FAIL, the lab is wrong, not the math — fix the lab first.

## Status

- 2026-12-11: first play session. PROCESS.py selfcheck PASS 11/11 in framework.
  Full `sh check.sh` running in background when this lab was written.

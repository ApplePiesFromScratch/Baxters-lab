# StmtPrice — draft, 2026-12-14

*Draft means draft: OPEN items are marked OPEN, numbers are from fresh runs
on 2026-12-14, evidence in `RECHECK.md` next to this file.*

## What StmtPrice is

Lean checking a theorem settles that *this statement* follows. It does not
settle that two statements are the same claim. StmtPrice prices the step
between "Lean checked it" and "the statements are the same claim": given
two statement forms, it hunts for a splitting witness, refuses equivalence
when one exists, stays at THETA when agreement is only on the grid it ran,
and pays FORCED-on-cut only when a declared finite cut is exhausted or a
kernel-checked equivalence is billed. The plant that started it: `a*a=a`
vs `a=a` agree at rate 1 on grid {0,1} and split at 2. Agreement is a
reading; identity is a different reading, never taken for free.

## Where it stands

- **v1** (2026-12-13): Lean `equiv_graph_reading` — graph form vs reading
  form of doubling, axiom-free, bill 26 thms / 88 defs, quot=0. Python
  mirror 9/9.
- **Torture** (2026-12-13): 12 kills against v1 (B1 hunt-gap through B11
  unanchored audit). Fuzz 238 pairs vs brute force: 0 kills where the hunt
  reaches; the leaks were all at coverage and semantics edges. Largest
  rate-1 grid with a false identity: 51 points, witness 51.
- **v2 draft** (2026-12-13): every kill re-run as a sealed case — 15/15
  PASS, every plant flips, fuzz 238 pairs 0 kills, champion n=50 refused
  witness 51. Fixes: hunt where you read (grid ∪ search ∪ finite_V), empty
  cut pays nothing, V stated bool-or-REFUSE with named V-leaks, REFUSE as
  a reading, distinct-input rate, field-wise audit parsing, recompile
  anchor.
- **Real pairs** (2026-12-14): 6 pairs from your work, tiers sealed before
  the run, ALL PASS — doubling FORCED-on-cut; `max(a,0)==a` refused at
  −50 despite rate 1 on a≥0; the (9,6) pair refused at −3 despite rate 1
  on {0,3}; hidden refusal `1/(1/x)` refused at 0; doubling with no cut
  declared stays THETA.
- **Recheck** (2026-12-14, your instruction): everything re-run top to
  bottom, from lab root and from `/tmp`. Every recorded verdict
  reproduced; no bill moved (4 + 14 + 35 bills field-equal to fresh
  compiles). One new kill found — B12, below.

## What the Lean draft adds (`lean/StmtPriceV2.lean`, 35 bills, all axiom-free except the funext plant)

1. **The maxN bridge is closed.** Torture left "maxN = Nat.max" OPEN
   because core's route bills propext (73 thms). The bridge
   `maxN_eq_max`/`minN_eq_min` bills 27 thms each, axiom-free, by proving
   the succ-succ steps from `Nat.max_def` instead of using core's
   propext-carrying `Nat.succ_max_succ`. Core `max+min=a+b` via the bridge:
   **39 thms, no axioms** (core route: 73 + propext; own recursion: 10).
   The funext step `maxN = max` as functions bills Quot.sound (29 thms,
   quot=3) — pointwise agreement is not function identity, and now it has
   a price tag.
2. **Refusal-aware statement forms.** `(a/b)*b=a` in valQ form vs nd form:
   equivalent on the `b≠0` cut (74 thms — most of it is `valQ_ok`'s
   closure, i.e. the answered-value characterisation is the expensive
   step), refused unconditionally with witness at b=0 (32 thms). An
   end-only checker (still-check only the final denominator) agrees
   wherever valQ answers, answers on `hidden` where valQ refuses, and is
   provably not valQ (19 thms) — the hidden-refusal discipline, in Lean.
3. **Two new real pairs, priced.** x⁵ forward-vs-backward rate (Learn):
   general equivalence 88 thms; your `x5_rate_forward` by `decide` at one
   environment bills 8 — the general statement costs 10× the point check.
   Rate-vs-backward for `x/(x+1)` (Div): equivalence 96 thms on the
   `x≠−1` cut; unconditionally both forms are refused at x=−1, so their
   equivalence holds vacuously (19 thms) — equivalence ≠ truth, priced.

## B12 — the kill this recheck found

v2's bill parser expects field order `thms/defs/quot/axioms`; Price.lean
emits `axioms/ctors/types/defs/thms/recs/quot`. On real compiler output
the parser reads **zero** bills. `audit_ok2` fails closed on real text, so
no false PASS was ever issued — but the recompile anchor had never
actually run on real output, because v2's audit tests used hand-written
texts in the parser's own order. My recheck's first run repeated the
mistake (`{} == {}` passed vacuously) and its plants caught it; the
restated recheck parses order-insensitively with a count bar and passes
non-vacuously. The one-regex fix to `stmtprice2.parse_bills` is ready but
**not applied** — the artifact under recheck doesn't get edited to pass.
Tier: EMPIRICAL. This is RIGOR 8/10 in my own tooling: the test texts and
the parser agreed because both came from the same wrong assumption.

## Tiers, with numbers

- **FORCED-on-cut:** all 35 Lean bills (kernel-checked, reproduced on two
  fresh compiles; `maxN_add_minN` 10/34 reproduces the torture bill
  exactly). v1's `equiv_graph_reading` 26/88 stands.
- **EMPIRICAL:** Python mirror — v1 9/9, torture harness PASS (fuzz 238,
  0 kills), v2 15/15, real pairs 6/6, all from two cwds, plants flip.
- **OPEN:** wider fuzz grammar; Lean `a/b` vs `a*(1/b)` race via
  `GD.sameRatio`; a Lean-side pricing engine (the draft proves
  equivalences/refusals — it does not mirror `price_pair2`'s tier logic);
  the B12 fix; the port.

## The adoption question

Three options, with what each still needs:

1. **Adopt v2 as the lab mirror, with the B12 fix as a v2.1 restatement**
   (case: B12). Evidence: 15/15 with plants flipping, 6/6 real pairs,
   recheck clean. Cost: one regex + count bar, re-run 15/15 (C10/C11 texts
   would need real-format counterparts so the anchor runs on real output).
2. **Port the Lean draft to PL-LEAN as `PLC/StmtPrice.lean`.** The draft
   is A1t-clean (rw/show/exact/plring/decide only, no sorry) and compiles
   against PL-LEAN oleans from the lab. Still missing before port:
   bills re-verified inside `lake build` + the audit gate (oleans are the
   same, but the port should prove it in-tree); naming/namespace
   (`StmtPriceV2` → ?); the duplicated `#bill` elaborator (Price.lean
   already carries the counter — the port should use it, not copy it);
   `maxN`/`minN` placement (PLC.Nat has no max/min of its own, so the
   bridge to core `Nat.max` is the statement to carry); and a decision on
   whether the Python mirror stays lab-side (it would — PL-LEAN ports the
   theorems, not the pricing engine). The B12 fix should land first
   either way, so the lab mirror's anchor reads real output.
3. **Keep as draft, run more real pairs first.** The six pairs cover
   doubling, max/min, (9,6), hidden refusal. Untested shapes: Tape/Learn
   step claims restated two ways, Ring norm-vs-sound forms, Conflate
   K-forms. Cheapest next evidence if you want more before deciding.

My read, for what it's worth: option 1 now (the B12 fix is small and the
case is clean), option 2 after the in-tree bill check — the bridge result
(39 axiom-free vs 73 + propext) is the kind of thing PL-LEAN exists to
hold. But it's your call, and nothing here is ported or adopted until you
say so.

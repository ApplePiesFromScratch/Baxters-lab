# StmtPrice — pricing the step from "checked" to "the same claim"

Built 2026-12-13 (Sunday afternoon) as the concrete next step from that morning's briefing:
the Lean-avalanche de-reification found four AI-era math results at four different check
levels, and the missing instrument was a statement-price check beside Price.lean — two
differently-written formal statements of one claim, both implications proved, the equivalence
itself audited, sealed with a plant that agrees on every tested case but is not equivalent.

**V** = PLC statements over Z / R readings / graphs (Lean side); integer predicates (Python side).
**G** = prove both implications / exhaust a finite V / hunt a splitting witness; bill the
distinctions with Price.lean's own counter.
**θ** = grid agreement alone is refused as identity (THETA). Identity is paid only by both
implications proved, or by exhausting a declared finite V (FORCED-on-cut), or refused with a
named witness.

## What ran

- `StmtPrice.lean` (imports PLC.Identity + Price from PL-LEAN, compiled against its oleans):
  - `equiv_graph_reading : S_graph ↔ S_reading` — graph form vs reading form of the doubling
    claim, both implications proved. The S_graph → S_reading direction cannot go by
    instantiation (fwd's pin rate is only 0 or 1, so S_graph's grid never reads an arbitrary
    rate); it routes through `double_scale`. Naming that route is the price record.
  - Plant: `P : ∀ a, a*a = a` vs `Q : ∀ a, a = a` agree on the whole grid {0,1}
    (`plant_agree_grid`) and are not equivalent (`plant_not_equiv`, witness 2: 2*2=4≠2).
  - Audit (`lean_audit.txt`): both theorems axiom-free; bills — s_graph thms=24,
    s_reading thms=19, equiv_graph_reading thms=26 defs=88 quot=0, plant_not_equiv thms=11.
- `stmtprice.py` + `check_stmtprice.py`: **PASS 9/9**, every check with a plant that flips it
  (broken checker declaring identity from grid agreement; doctored audit line). Unbounded
  search stays THETA; only a declared finite V pays FORCED-on-cut.
- `shots/stmtprice.png`: the plant table, witness boxed. Checked visually, not just by count.

## Failure kept

First check run FAILED check 1: the sealed bar named witness 2, but search order
`range(-50,51)` returns −50 first — also a true witness ((−50)²=2500≠−50). The bar was wrong
about search order, not about refusal. Restated per RIGOR 4 (witness must split with
derivation checked; canonical order 0,1,2,… must return Lean's 2), original failure recorded
in the checker itself. First Lean draft also failed: `Nat.noConfusion` did not close 4=2 as
written; fixed with an explicit `(4:Nat)=2` absurdity via `decide`, still axiom-free.

## Tier and falsifier

Tier: FORCED-on-cut for the two Lean theorems as compiled (kernel-checked, axiom-free);
EMPIRICAL for the Python mirror's discipline. Falsifier: a pair this instrument tiers
FORCED-on-cut or axiom-free-equivalent that splits on an input inside its declared V, or a
Price bill that changes under a recompile. OPEN: porting `StmtPrice.lean` into PL-LEAN as
`PLC/StmtPrice.lean` (James's call — his repo), and applying the same price record to a real
avalanche-style pair (two formal targets of one human conjecture).

## Week ahead (from Sunday 2026-12-13)

- **Tonight 20:00** — evening debrief (scheduled): StmtPrice mechanics + the search-order
  failure as the day's heuristic case.
- **Mon 08:21** — morning briefing (scheduled): overnight lab movement + de-reified science.
- **Waiting on James (already asked, resting):** Engineering cut choice (framework's
  workbook_verified.py + regenerated manifest, or restore Engineering's own copy);
  Facebook account switch, which unblocks the (9,6) repost and the two-cut Reel.
- **Next build candidate:** StmtPrice applied to an avalanche pair — pick one of the week's
  four results, write its human claim and formal target as two statements, price the step.

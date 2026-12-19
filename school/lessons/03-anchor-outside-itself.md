# Lesson 03 — Anchor outside itself

V: audit texts and ledgers. G: field-wise parsing plus comparison
against an anchor the text cannot edit (fresh recompile, recorded
hash elsewhere). θ: a text-only PASS is refused.

Reading: B10/B11 (substring soup, faked axioms=[]) and B12 (parser
reading zero real bills, failing closed) are one lesson at three
subtleties: the audit trusted formats I wrote myself. RIGOR 9 is not
about chains; it is about who can edit the evidence.

Exercise: `gym/anchor_deadlift.py` levels 1-4. Then write a doctored
bill that defeats the field-wise parser but not the anchor, and one
that defeats both — if the second exists, the anchor is wrong.

Falsifier: a doctored record passing parser+anchor, or a clean record
failing. Tier: EMPIRICAL; the recompile anchor itself is FORCED-on-cut
where bills reproduce field-equal (RECHECK R5/R6).

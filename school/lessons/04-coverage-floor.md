# Lesson 04 — Coverage floor before pricing

V: check-selection under a budget. G: hard coverage floor (one narrow
check per fault family), then info-priced stopping. θ: a check is
bought only if its reading can move the tier decision.

Reading: COMBO won inside the Witness Game and lost on transfer —
marginal-q ordering starves exclusive-coverage families (q orders by
frequency, not value). HYBRID won both base rates. Curiosity pays
exactly where a reading can move a future action; elsewhere it is a
frontier tax.

Exercise: `gym/coverage_press.py` (floor vs naive budgets), then
`lab/checkprice/checkprice4.py`. State the floor for StmtPrice's own
check suite: which fault families, which narrow check each?

Falsifier: a tiered claim flipping on a family the floor skipped.
Tier: EMPIRICAL.

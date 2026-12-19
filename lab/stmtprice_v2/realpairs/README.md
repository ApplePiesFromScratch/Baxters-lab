# StmtPrice v2 on real pairs — 2026-12-14 morning

V = bool-or-REFUSE readings over Z inputs. G = price_pair2 (hunt grid ∪ search ∪ finite_V, cached readings). θ = sealed tiers in run_realpairs.py, written before the run. Tier: EMPIRICAL (Python mirror). Falsifier: any sealed tier missed, or the hunt-gap plant failing to flip pair C.

| Pair (source) | Sealed | Got | Witness |
|---|---|---|---|
| A doubling: a+a==2a vs reading (2a;2), finite cut −50..50 (PL-LEAN equiv_graph_reading) | FORCED-on-cut | FORCED-on-cut, rate 1, hunted 101 | — |
| B1 max(a,0)+min(a,0)==a vs True, finite cut (price-race max/min case) | FORCED-on-cut | FORCED-on-cut, rate 1 | — |
| B2 max(a,0)==a vs True, grid a≥0 | REFUSED | REFUSED, grid rate 1 | −50 (hunt order; bar first said −1, restated RIGOR 4, split brute-verified) |
| C (9,6) collision: x·x==9 vs 3x==9, grid {0,3} (Facebook reel pair) | REFUSED | REFUSED, grid rate 1 | −3 |
| D hidden refusal: 1/(1/x)==x vs True, grid 1..50 | REFUSED | REFUSED, grid rate 1 | 0 (REFUSE vs True) |
| E doubling with no finite cut declared | THETA-grid-agreement-only | THETA-grid-agreement-only | — |

Plant: hunt-gap reintroduced on C (witness −3 in grid, outside search) flips REFUSED → THETA; v2 holds REFUSED. All 6 cases + plant PASS (results.json). v2 check re-run same morning: 15/15.

Reading: v2 pays exactly where a finite cut was declared and hunted (A, B1), refuses agreement-as-identity with a named witness (B2, C, D), and stays THETA when no cut is declared (E) — the discipline the torture test demanded, now on pairs from the repos rather than synthetic ones. SEARCH-ORDER recurred in my own sealed bar (B2): witness order is hunt order, not nearest split — logged, bar restated with the case.

Still OPEN: Lean-side v2, maxN bridge. Adoption of v2 as lab mirror remains James's call; this run is the evidence for it.

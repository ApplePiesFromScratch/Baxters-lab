# Seal — involutive NOT rigor check (2026-12-17, before running)

Claim under test (framework repo, 4 locations):
"Demanding an involutive NOT with no fixed point forces V={0,1} uniquely"

V/G/theta of the claim as stated:
- V: any set of values (the claim quantifies over value sets).
- G: one unary map NOT: V->V with NOT(NOT x)=x (involutive) and
  NOT x != x for all x (no fixed point). No other structure named.
- theta: the demand itself — both properties must hold for every x.

Bars (sealed before enumeration):
B1: Counterexample hunt. If any |V|>2 structure satisfies G as stated,
    the claim as stated is REFUTED. Enumerate all fixed-point-free
    involutions on n=1..8; count them exactly.
B2: Premise pricing. For each candidate extra premise (antitone on a
    chain; bounded lattice + De Morgan complement; Boolean algebra;
    LNC+LEM value identities with lattice meet/join; chain + LNC;
    NOT = 1-v on V subset of [0,1]; designation bivalence), determine
    mechanically (n<=8 exhaustive where finite) whether |V|=2 is
    forced, and exhibit the smallest counterexample where not.
B3: Minimal forcing set. Identify the weakest natural premise
    combination that forces |V|=2, verified mechanically, with a
    proof sketch.
B4: Plants. (a) An involution WITH a fixed point must be refused by
    the checker. (b) A non-involutive fixed-point-free map must be
    refused. (c) Odd-cardinality finite sets must yield zero
    fixed-point-free involutions (parity check).
B5: Coverage. Determine whether the framework repo's own check suite
    tests the insight claim on any |V|>2 carrier (read the checks;
    run the carrier check suite if runnable).

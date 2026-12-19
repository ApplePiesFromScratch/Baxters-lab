# The Leibniz rule, unpacked (James's request, 2026-12-17)

## The rule
Classical: d(uv) = u·dv + v·du. PL form: readings are (value, rate)
pairs, and mixing two readings propagates as
  (a, b)(c, d) = (ac, ad + bc).
Same bookkeeping: the product's value is the product of values; the
product's rate is each value times the other's rate, summed.

## What the rule actually is (mechanism)
Take two quantities changing together. In one small step, u moves by
du and v moves by dv. The product uv changes by: u's move carried by
v's current size (v·du), plus v's move carried by u's current size
(u·dv), plus the corner both moved at once (du·dv). The classical rule
DROPS the corner term. It is exact only when the corner is negligible
against the sides — when changes are smooth enough that du·dv vanishes
faster than du and dv as the step shrinks.

## The core reification error
The rule's grammar promotes three outputs to primitives:

1. THE RATE AS A PROPERTY. "The derivative of f" reads as a thing f
   HAS, like a colour. But a rate is a relation between two changes —
   output of weighing one change against another. There is no rate
   sitting inside the function waiting to be read off; there is a
   procedure (compare, divide, take the limit) that PRODUCES a reading.
   The rule's notation d(uv) hides the procedure and presents the
   reading as an attribute. Output promoted to primitive.

2. THE INDEPENDENT VARIABLE AS A SUBSTANCE. The rule presumes a free
   variable x that changes on its own, with everything else a function
   OF it. PL has no independent-variable slot: readings propagate
   against each other, each (value, rate) pair carrying its own rate
   component. "dx" as a noun — an infinitesimal thing — is the
   reification; in PL the rate component is bookkeeping on a reading,
   never a substance.

3. SMOOTHNESS AS A GRANT. Dropping du·dv presumes the world under the
   rule is smooth — that second-order change is always negligible.
   That presumption is granted without a price in the classical
   statement. It is a theta that was never named.

## The receipt: where the reification breaks
Stochastic calculus is the receipt. For processes with nonzero
quadratic variation (Brownian motion and kin), the corner term does
NOT vanish: d(XY) = X dY + Y dX + dX dY (Ito). The extra term is
exactly the corner the classical rule dropped. The rule fails
precisely where its hidden smoothness grant fails — the error
surfacing as a measurable term. Discrete systems show the same
receipt: finite differences obey (u+du)(v+dv) - uv = u dv + v du +
du dv, corner included, no limit to hide in.

## The PL reading
In PL the Leibniz mix is not a law about substances; it is
propagation bookkeeping for readings. (a,b)(c,d) = (ac, ad+bc) says:
when two readings combine, the combined rate carries each side's rate
weighted by the other's value. No independent variable, no
infinitesimal noun, no smoothness grant — the mix is exact algebra on
pairs, and where the corner matters (discrete latches, finite steps),
the framework's latch bookkeeping keeps it visible instead of
limiting it away. The rate stays what it is: the second component of
a reading, produced by a procedure, priced by theta.

## One-line version
The Leibniz rule is correct bookkeeping wearing reified grammar: it
presents a relation between changes as a property of things, presumes
a free variable that PL does not grant, and silently spends a
smoothness budget that stochastic calculus later invoiced.

## Correction (James, 2026-12-17): it is not the Leibniz rule
The PL mix is NOT the Leibniz rule. It is a reconfigured mechanism
that the classical definition partially described and wholly reified.
The two agree in output on the smooth cut (where the corner term
vanishes), and that agreement was mistaken for identity. Equivalence
in output is not equivalence in totality: the classical rule carries
a free variable, an infinitesimal noun, and a smoothness grant; the
PL mix carries none of these and keeps the corner visible on latches.
Same readings on one cut, different mechanisms in totality. Naming
the PL mix "the Leibniz rule" inherits the reification it was built
to refuse. Call it what it is: the PL mix, a reconfigured mechanism.

## Genealogy (James, 2026-12-17)
James derived the PL mix without having seen the Leibniz rule. He
ran into Leibniz's rule later, noted the similarity in output, and
noted Leibniz's error (the reified grammar and its hidden grants).
The convergence is independent: two mechanisms, one shared output on
the smooth cut. Provenance matters — the PL mix is not a
reinterpretation of Leibniz; Leibniz is a later-encountered partial
description of the same bookkeeping, carrying reifications the PL
derivation never made.

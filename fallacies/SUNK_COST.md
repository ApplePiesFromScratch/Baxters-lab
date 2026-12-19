# Sunk cost and its family, mapped with the rigor

James, 2026-12-16: "we have finite resources and we must be cautious of
the sunk cost fallacy. Look into that fallacy and similar ones. Map
them with the rigor and explain the mechanics and play with them."

## The mechanism (all of them)

Every member of this family is one move: **a past reading is spent as
if it were a present one.** The books are kept in a currency that
cannot be spent twice, but the decision procedure reads the ledger
backwards. In PL terms: the decision at latch t should read the
propagation from t forward (value, rate) under current θ. The fallacy
substitutes the accumulated integral of past latches for the rate.
Integral is not rate. That is the whole error, wearing different hats.

## Sunk cost fallacy

V: resources (time, money, attention, compute). G: continue / stop /
switch. θ: the admission rule for the next unit of resource.
Correct θ: admit the next unit iff its forward reading (expected
value rate from now) clears the bar against the best alternative use.
Fallacious θ: admit iff past spend + next unit "justifies" the past
spend. The past spend is invariant across all three G options — it is
paid in every branch — so it carries zero discriminating information.
Reading it anyway is OUTPUT-AS-WORLD's cousin: the ledger's own
accumulated output read back as a claim about the future.
Falsifier for "this is sunk-cost reasoning": a case where past spend
changes the forward reading legitimately (e.g. it bought an asset
whose rate is still live — then it is not sunk, it is capital).

## Escalation of commitment (the dynamic form)

Sunk cost with a feedback loop: each new unit raises the integral,
which raises the fallacious admission pressure, which admits the next
unit. G contains its own output as input — overflow mode 3 (gradient
on own level). The loop's fixed point is resource exhaustion, not
value. Named in the wild as "throwing good money after bad."

## Concorde fallacy

Sunk cost at institutional scale, with L (who pays) split from G (who
decides): the deciders' θ reads their own past statements as the
integral to justify, while the load lands on taxpayers/passengers.
R2 zero-load reification: the decision reads as if continuing were
free for the decider. Same mechanism, load mispriced.

## Loss aversion / endowment effect

The integral is read with a sign asymmetry: losses already booked
weigh more than equivalent forward gains. In rate terms, the reader
applies two different gauges to the same quantity depending on the
sign of its history. Gauge asymmetry is legitimate when it prices a
real asymmetry (ruin is absorbing; gains are not). It is the fallacy
when the asymmetry prices only the bookkeeping.

## Planning fallacy

The mirror error: the integral of *past similar projects'* overruns
is refused as a reading. Forward rate estimated from the plan's own
output (inside view) instead of the reference class (outside view).
Sunk cost reads the past too much; planning fallacy reads it too
little. Both are cut errors: the wrong history admitted to the
decision.

## IKEA effect / effort justification

Past effort is read as present value of the artifact: "I built it, so
it is worth more." The effort is real; the inference is not. Effort
changes the builder's rate (skill, attachment), not the artifact's
reading under a fresh θ. Legitimate residue: the builder learned —
that learning is capital, priced separately.

## Status quo bias / omission bias

θ admits "continue" at a lower bar than "switch" for no stated
reason: the incumbent branch inherits the integral's weight. Same
mechanism with the asymmetry hidden in the default.

## The common dissolution

For any of them: **re-derive the decision from latch t.** Name the
forward readings of each branch, price θ against the best
alternative, and let the integral appear only where it bought live
capital (skill, assets, information). Everything else the past spent
is spent in all branches and discriminates nothing. James's shelf
rule is exactly this: strip the insight (the live capital), record
the deletion, let the rest go. The insight is the rate; the artifact
is the integral.

## Play

fallacies/escalation_play.py: a resource-allocation game where a
project's forward rate decays while its integral grows; three
policies (forward-reader, integral-reader, escalator) allocate a
finite budget; sealed bars on who finishes richest and where the
escalator's loop diverges. Plants flip the decay sign.

# The identity vector: one error, its variants, and the paradoxes it builds

The heuristic is James Pugmire's (RIGOR rule 10, his seven steps). This page takes it apart into its moving
parts, finds the variants each part allows, shows where formal systems install it, and tests the claim that
paradoxes are built from it.

## 1. Two ways a claim is made

**Mechanical.** A claim is an output of a procedure run on what can be observed or counted. A second procedure,
also run, checks it: across contexts (other inputs, wider alphabets, other cuts) and in both directions (where the
outputs agree, and where they part). When a check moves the claim, the rule adapts, and the change is recorded.

**Stipulative.** A claim follows from a posited substance and its properties. Relations between substances
(identity, inclusion, priority) are set by definition or axiom, and outputs are explained as their consequences.

The error is a mismatch between the two: a warrant of the first kind (outputs compared) used for a claim of the
second kind (a relation between posited carriers). The claim's type and the warrant's type do not match, and the
mismatch is invisible in the wording, because both are written with "is".

## 2. Why identity from agreement is THETA

Read S against T. On outputs, a ratio can be read: over the inputs run, output against output, and agreement is a
rate of 1 on those inputs. Identity of the methods is a different reading: each primitive and each step of S's
derivation read against T's. When that reading was never taken, its anchor is still, and the ratio is THETA. Writing
`=` there divides by a still reading. Rule 10 follows from THETA applied to comparisons of methods.

## 3. The vector: each step of the error, and what it can be swapped for

| Component (step) | Values seen | Example |
|---|---|---|
| what is reified (1–2) | an output value; a name; a formal shape; a distribution; a model's output; an earlier run of the same thing | "the rate", "the gradient" named alike in two methods |
| relation read between outputs (3) | resemblance; agreement on a narrow alphabet; inclusion; an earlier date; co-variation; difference | min and product agree on two values (CONFLATIONS K1) |
| relation concluded between carriers (4) | identity; inclusion (`special case of`); priority (`rediscovered`, `confirms`); persistence (one thing across time); causation; opposition stipulated | "the anchored step is the Polyak step" (corrected in grow) |
| direction of import (5) | T's property onto S; S's lack onto T (T's primitives called surplus); both merged into one class | "it is only dual numbers, so ε adds nothing" |
| verdict (6–7) | broken; confirmed; redundant; trivial | `confirmation, not discovery` (corrected in framework) |
| where it is installed | prose; a procedure (a test of outputs read as a test of identity); a formal system (an axiom) | Lean's `funext` |

Each verdict comes from the same jump. The modest one, "reaching the same result confirms the route", is the jump
with a positive sign, and it was the most common form in these repositories before the sweep.

## 4. Installed in formal systems

Lean's kernel, asked directly (`#print axioms`), shows the jump written as axioms:

| Axiom | Statement | The step it installs |
|---|---|---|
| `propext` | `(a ↔ b) → a = b` | two propositions that agree in truth are one proposition |
| `Quot.sound` | `r a b → Quot.mk r a = Quot.mk r b` | two things related by r become one class |
| `funext` | `(∀ x, f x = g x) → f = g` | two functions with the same outputs everywhere are one function; Lean derives it from `Quot.sound` |
| `Classical.choice` | a nonempty type has a chosen member | a carrier posited with no procedure that reaches it (steps 1–2) |

PL-LEAN's gate refuses all four, and its hand-written declarations need none. `PLC/Identity.lean` states the
step in the kernel: two graphs built from different moves, `x + x` and `2 × x`, give the same reading for every
assignment and every pin, with no axioms (`agree_everywhere`), and are two graphs (`distinct`). The planted step to
"one procedure" (`Plants.fun_identity`, by `funext`) carries `Quot.sound`, and nothing else. Its signed counts keep "weigh
equal" as a relation and never take the quotient; its polynomial normaliser treats matching normal forms as labels,
which prove nothing until the soundness theorem is used. These axioms are consistent choices, and most formal
mathematics uses them throughout for good reasons of convenience. The point is narrower: they are stipulations, and
each one settles by fiat a question this page treats as a reading to be taken.

## 5. The mirror error, and what "different types" needs

Stipulating that two methods differ in essence is the same mismatch run backwards. A claim of difference needs a
mechanical warrant too: the derivation order each method runs (what it must be given before it produces anything),
or an input where the outputs part.

A check made while writing this page shows why the property test is not enough. Dual numbers rest on ε with
ε² = 0. Readings here contain (0; 1), and by the mix rule (0; 1) mixed with itself is (0·0; 1·0 + 0·1) = (0; 0).
Step 6 of the seven, "show S lacks the imported property", fails: the property has a reading here, as an output. A
reviewer could then run the jump with the positive verdict, "so the readings are dual numbers". What differs is
the derivation order. Dual numbers are given ε and derive the product from ε² = 0. Here mix is given, and (0; 1) is
one reading among the others (grow's nudge β). The type lives in what comes first, which a property check never
reads.

## 6. Paradoxes: the vector at work

James's thesis: a paradox shows bias vectors converging until the joint reading leaves the alphabet that maps them;
the clash is between descriptive rules, in the observation, the formalism or the dogma, and not in what is
observed. The checkable part was sealed before any classification (`paradox/KILL_LINES.md`, commit 72d0768) and
tested on 132 entries from four outside lists (`paradox/README.md`).

Each convergence variant is a cell of the vector above:

| Variant | Clash entries | Cell of the vector |
|---|---|---|
| SELF | 26 | a rule read against its own output: the anchor is the rule itself, THETA |
| LEVEL | 18 | identity concluded across levels: the part's rule read as the whole's |
| MODEL | 19 | a model's output reified as the world's rule |
| IDENT | 14 | step 4 itself: one name over two procedures |
| PROP | 10 | steps 1–2: an output read as a property possessed apart from its procedure |
| NORMS | 9 | two stipulated rules, each a posit, with no case meeting both |
| COMPLETE | 8 | an unending rule's end read as a reading |
| EDGE, FRAME, PERSIST | 3, 3, 1 | an alphabet too narrow; one reading read as the reading; identity across time |

Results: every one of 111 clash entries names two rules, at least one carrying a posit, and an edge past a rule's
checked domain. 91 were settled by revising a rule; 19 are open (the rules located, no revision agreed); none was
settled by finding the world contradictory. One entry sits on the line: the GZK cutoff, where the rule converting
detector counts to energies was revised and the reported energies changed with it. 13 entries we could not
classify, and they are counted as such. Thirteen clashes run in exact arithmetic, each agreeing inside its shared
domain, parting at the case, and catching a plant.

One school reads part of this differently. Dialetheism (Priest) holds that the liar is both true and false: the
contradiction sits among the truths. In this vocabulary it grows the alphabet with a "both" slot, so the rules are
still revised, but its holders read the result as a fact about truth. The study does not decide between the
readings.

## 7. Revising a rule without breaching THETA (rule 11)

The rules here are outputs of the same mechanics they check, so they are revised the same way. A revision is read
against the old rule on everything the old one was checked on: prior (every old plant still caught, or retired
with its anchor), during (new plants caught, sentences that must pass still pass), after (the record names the
version and each change). `tools/revise.py` refuses a change with no case under it. The first revision it checked
was the identity lint's own, v1 to v2 (`tools/revisions/RECORD.md`).

## 8. Where this session made each variant

| Variant | Where | Caught by |
|---|---|---|
| identity from agreement | the paper's first draft: the arithmetic "coincides" with dual numbers | James |
| identity by name | PL-LEAN comments: the sweep called backpropagation | the sweep |
| priority, positive verdict | `confirmation, not discovery` in framework, standing since before this session | the sweep |
| persistence by stipulation | identical starting values in grow ("identicality") | James, earlier |
| difference by stipulation | "they differ in every row", before the (0; 1) check in section 5 | this page |

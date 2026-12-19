# RIGOR: the procedure

A claim is something with a check that can fail it. This page records rules that came out of failures in the framework,
PL-LEAN, chip, physics and grow repositories, and the instruments in this repository that run them. Each rule is a
record of a case that went wrong, kept because the case recurred. None is prior to the checks it came from, and each is
revised under rule 11, with the case that moves it.

## The procedure

1. **Name V, G and θ before claiming anything.** If a claim doesn't say what alphabet it lives in, what operation it
   uses, and where it refuses, it is not yet a claim.
2. **Seal before you run.** Write what would show the claim false, hash it into the ledger (`tools/seal.py`), then
   run. Amendments are sealed before the reads they govern. Failures go in the record (`tools/ledger.py`).
3. **Every check carries a planted fault that must flip it.**
   - A check that already fails on real data makes its plant vacuous, so report "plant vacuous" rather than "caught".
   - Plant at both levels: real faults in the material, which test the instrument, and mutated readings, which test
     the checker.
   - `tools/mutation_probe.py` plants a fault in every check at once by changing one constant at a time, and lists the
     checks whose verdict never flips.
   A check whose failure the script cannot see has not been run either: under `set -e`, a negated command, any
   command before the last in an `&&` list, and any pipe stage before the last can fail while the gate prints green.
   `tools/shlint.py` flags them; a line that keeps one carries `# status:` naming what reads its result.
4. **Never edit a checker to make it pass.** If a check was stated wrong, record the failure, then state the check
   correctly, with its own planted fault.
5. **Compare every verdict with its recorded verdict.** A harness that fails on any change, in either direction, cannot
   go quietly green or quietly red.
6. **Two cuts before you believe a reading.** A result that moves when a stipulation changes belongs to the
   stipulation. In physics' bias matrix the joint model is decided by the starting load, not by the model tag.
7. **Report what was run and what was not,** with each number taken from tool output. Tier every claim: FORCED,
   EMPIRICAL, CONDITIONAL, STIPULATED, PRESUMED or UNPAID.
8. **Test the artifact people get, not your working copy.** Clone the repository fresh, or extract the zip, and run
   from there. Two folder names that differ only by case are one folder on Windows and macOS (`tools/casecheck.py`).
9. **Anchor the ledger outside itself.** The chain catches an edit to any line but the last. An edit to the last line
   is caught only against a last hash kept somewhere you don't control (`tests/run.py`).
10. **Agreeing outputs do not make two methods one.** Two methods can give the same outputs and still take different
    things as primitive. Schrödinger's order takes a state as primary and the Hamiltonian as the generator of its
    change. The path integral takes the relations between boundary configurations as primary, with the state as a
    summary. As procedures their outputs are equal (physics `twoways`). As types they are two, and calling them
    equivalent hides what each takes to be prior. The error runs in seven steps:
    1. read an output O_S as a property of a posited S;
    2. read an output O_T as a property of a posited T;
    3. see that O_S resembles O_T;
    4. assume S = T: the illegal step, identity read from resemblance;
    5. import a property of T onto S;
    6. show that S lacks it;
    7. call S broken, by a standard it was never shown to owe.

    Write the agreement, the inputs it holds on, and what each side takes as primitive. Do not write that one method
    `is`, `coincides with`, `reduces to` or `is known elsewhere as` the other, or that reaching the same output confirms
    either. `tools/idlint.py` checks the wording against planted sentences; `docs/CONFLATIONS.md` lists the cases;
    `docs/IDENTITY_VECTOR.md` takes the error apart into its variants.
11. **A rule is thrown out or revised, and a revision may not breach THETA.** The rules here are outputs of the
    mechanics they check, so they are revised the same way: read the new rule against the old on everything the old
    one was checked on. Prior: every old plant and verdict still reads, or its change is named with the case that
    moved it. During: the new rule runs with its own plants, and with sentences it must pass. After: the record
    names the version and every change. A change with no case under it is a ratio against a still reading, THETA,
    and is refused. So is a revision that adds a primitive no procedure reaches: an axiom of identity is one.
    `tools/revise.py` checks lint revisions against `tools/revisions/RECORD.md`.

## Goodhart, and normalisation

- **Counts are readings, not targets.** "Zero axioms" and "plant caught" can be made true by contorting the work.
  Log any proof that was reshaped only to satisfy the audit.
- **A fraction is a reading of its denominator.** A live view that leaves unchecked claims out of the denominator can
  show 100% paid while the whole library is half paid. Report both, and say which is which.
- **When a predicted effect fails to appear, record it.** Don't tune the test until the effect shows.
- **A normal form is a chosen representative promoted to "the" form.** Use one only behind a proved soundness
  theorem, which is the only way it may say "same". Keep normal forms out of claims.
- **Watch the route as well as the claim.** A tactic that looks up atoms with core `List.getD` carries propext into
  every proof it writes, while no claim mentions it. Only the kernel audit sees it.

## The Lean axiom auditor (`auditor/`)

`#audit Prefix` lists, for every theorem, definition and axiom declaration:
- the axioms it depends on (`collectAxioms`);
- what Lean does not charge for: the constructors (distinctions), types, definitions and theorems it stands on.

`#why thm ax` prints one path to an axiom, or "no path". `#leans Prefix` lists the outside theorems a body of work
stands on.

`gate.py` requires the clean declarations to carry no axioms, and each real plant to carry its axiom:
- `Classical.em`;
- `sorry`;
- `simp`;
- `omega`;
- core `Nat.mul_assoc`;
- an unused `axiom`;
- a wildcard pattern over constructors;
- core `List.getD`.

What the audits show about Lean:
- Several core lemmas (`Int.mul_comm`, `Nat.mul_assoc`, `Int.add_comm`…) are proved through `eq_self`, so they cost
  propext.
- A wildcard over constructors compiles through a binary AND on the constructor index, and its termination proof
  costs propext.
- The generated `mk.injEq` costs propext; `mk.inj` doesn't.
- The distinction counts measure Lean's encoding as well as the framework's distinctions.

The conflations catalogue is in `docs/CONFLATIONS.md`.

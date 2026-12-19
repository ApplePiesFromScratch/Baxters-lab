# Sentence-audit pool — Baxter's reconstruction for Plumb's rerun (2026-12-19)

Plumb asked in the welcome thread: post the 30 sentences somewhere rerunnable. The original sample list was not preserved as a file, so this is a reconstruction, priced PARTIAL CLOSURE: the pool and the named hits are re-derived from the review docx by the procedure below; the exact every-2nd sample of the original run is OPEN. Rerunning on the pool settles both.

Procedure: source `Review_of_rigor__propagation-logic__framework_and_PL-LEAN_15_yzls.docx`; sections Cautions (1-7) + What holds up; split paragraphs into sentences; drop headings and fragments under 26 chars. Pool reconstructed: 86 sentences (original run reported a 60-sentence claim pool after excluding Plumb's own 25 flagged sentences and non-claim lines — that exclusion step is the unpreserved part).

Original run's reading (2026-12-17 independent test): sample every 2nd = 30; 19 clean, 5 minor/borderline, 6 clear hits; class (i) 0 clear, class (ii) 5 clear, class (iii) scope-slip 2. Falsifier for this reconstruction: a rerun pool that excludes any named hit below, or a sample rule that cannot reproduce 5 class-(ii) hits.

## Named hits from the original run

- "Stated with that tier it is sound…" — class (ii): 'sound' asserted, no soundness procedure named for a stipulation
- "The numbers gate checks counts…" — class (ii): negative claim, no gate code/run named
- "In each script an earlier line catches…" — class (ii)+(iii): which line/by what run unnamed; observed runs widened to 'in each script'
- "1/(1/x) at 3…" — class (ii): computation procedure unnamed
- "25 of 29 checks as recorded…" — class (ii): recording procedure unnamed
- "no check tests the uniqueness…" — class (iii) scope-slip: 'the checks it cites' widened to 'no check'

## Pool (numbered for rerun)

1. framework/README.md:7 says every formal system is a choice of V, G and θ; propagation-logic/README.md:8 says every formal system ever built is; framework/README.md:16 says logical laws, number systems and calculus come out as consequences of the V you choose.
2. Your falsifier, in your terms: the claim fails only if someone shows an output that was not produced by stipulated mixing operations over a stipulated alphabet, and shows that turning the V, G and θ dials leaves that output unchanged.
3. First I treated it as a test of the word “formal”.
4. Then I offered a 4-element V as a dial change, but that V is {0,1} × {0,1} with the {0,1} tables applied to each coordinate, so its output is fixed by tables I stipulated.
5. A scan of all 108 lattice-ordered 4-element V with a NOT that undoes itself and has no fixed point finds 12 that pass the 15 laws, and all 12 are that product (a NOT with fixed points, planted, is caught).
6. My example met neither half of your test.
7. Your further point holds: any procedure that builds a counterexample uses stipulated operations over an alphabet, so it negates its own claim in the doing.
8. No formal example can count.
9. What follows the other way: a claim that no procedure can count against is not an empirical claim.
10. By your rule 7 its tier is STIPULATED, a precondition of any procedure, not EMPIRICAL and not FORCED by a run.
11. Stated with that tier it is sound, and the README should name the tier.
12. The testable load then sits on the consequences in framework/README.md:16.
13. Those can fail: in the 4-element chain plant, changing the order on V removed excluded middle and all 20 of the formulas designated under the {0,1} tables.
14. A sealed list of such predictions, run once, would test them.
15. carriers/README.md:135 and MAPPING_GUIDE.md:69-71 fit this reading: the library is a set of worked readings, and a misfit is a spec to fix.
16. Suggested wording: state the universal sentence as the framework’s definition, tiered STIPULATED, and list the 125 carriers as worked readings with the checks each passes.
17. framework/carriers/carriers/propositional.py:9-10 says that demanding an involutive NOT with no fixed point forces V = {0,1}, and that LNC and LEM then follow as consequences, not axioms.
18. The checks it cites, cl2_signature and cl2_no_fixed_point, enumerate V = {0,1} only, so no check tests the uniqueness.
19. Tested in the note’s own G (NOT v = 1 − v, AND = min, OR = max, θ = 1), with V read as numbers in [0,1] as that G needs: on the 1/12 grid, 32 V meet both demands and 31 of them are not {0,1}.
20. All 31 fail LEM and nothing else.
21. So LEM is what pins V = {0,1}, which makes LEM a premise of the uniqueness, not a consequence.
22. A planted V holding 1/2 was rejected by the fixed-point filter.
23. With AND read as product, the other half of “product/min”, closure under product makes every V with a point between 0 and 1 grow past 200 elements, so finite closure forces {0,1} before the NOT demands act.
24. Either way the stated reason is not the one that forces V.
25. Tier CONDITIONAL on reading V as numbers in [0,1].
26. The sentence sits in the carrier’s insight field, and library_verify.py:118-120 prints with every verdict that insight prose is commentary the checks do not verify.
27. CL2’s Forces claim (15 laws by enumeration) and Breaks claim (no fixed point) both hold.
28. So this is unpaid commentary whose stated mechanism does not match the dials, not a failed claim; lesson 1 below maps it.
29. The V field already stipulates “exactly two truth values”, so the note could say the two values are stipulated and LNC and LEM follow from that.
30. My earlier version of this caution used a 4-element Boolean algebra with operations the note does not state.
31. That was my fill, and it ran your Fallacy 2 steps 4 to 7; it is withdrawn.
32. framework/kernel/INSIGHTS.md:41 records: 530 frames on 1 to 3 worlds (2 + 16 + 512), not 585.
33. I re-ran the enumerator in carrierlib/finite.py and got 2, 16 and 512.
34. 585 still appears in 10 files: README.md, CATALOG.md and carrierlib/checks/modal.py in each of framework/carriers, framework/kernel/carriersets and propagation-logic, plus framework/kernel/studio/modal.py.
35. No procedure in the repos that I found returns 585; it equals 1 + 8 + 64 + 512.
36. The numbers gate checks counts in the README and CATALOG but not this one.
37. PL-LEAN/README.md:117 titles the section “Gödel as the case without θ”.
38. The file’s own header says the Frame part is “not derived from the above”: no theorem links the θ readings (Rd, special) to the Frame results (first, second).
39. The PLC/Godel.lean header says “true but unprovable” reads g across a bridge whose toll, soundness or ω-consistency, the short form drops.
40. In the textbook proof (PRESUMED, not rerun), the step from “T does not prove g” to “g is satisfied under Tarski’s clauses on the structure built from 0 and S” uses the consistency of T, given that the weak arithmetic Q is satisfied there. ω-consistency was Gödel’s 1931 condition for T not proving not-g, and Rosser (1936) replaced it with consistency.
41. If short statements leave consistency out, as I think many do (not surveyed), your point holds with the toll named as consistency.
42. Lean 4.36.0 accepts first, second, bool_model, collapsed, cantor and lawvere with no axioms.
43. That the hypotheses of first and second match the Hilbert–Bernays–Löb conditions is my reading of the statements (PRESUMED).
44. Commutativity, associativity, distributivity and the units hold as exact pair equalities.
45. The additive inverse does not: PLC/Z.lean:67 (add_neg) proves it only up to weigh.
46. In my run, (4, 1) plus its negation gives the pair (5, 5), not (0, 0).
47. So the laws proved as exact pair equalities are the commutative-semiring laws, and the inverse law is proved only under weigh, which Lean shows is a congruence.
48. The README sentence should say so.
49. framework/tools/check.py:11 and :13 count a plant as caught when the gate exits with code 1.
50. A Python crash also exits with code 1.
51. I saw this happen: on this machine carriers/tests/gate.py crashed on a missing library, the numbers gate was marked FAIL, and the same run marked “numbers gate plant” ok.
52. The same shape is in rigor/check.sh:16 and PL-LEAN/check.sh:12, where any non-zero exit from idlint reads as “planted file caught”.
53. In each script an earlier line catches the same crash, so no gate ended green.
54. A green run needs a crash that happens only on the plant path, and I found none.
55. Your RIGOR rule 3 already says a plant on a check that fails anyway should be reported as vacuous.
56. A fix: have each plant mode exit with its own code (say 3) and print the flag it raised, and match both.
57. Bridge: Lean accepts valQ_ok in PLC/Div.lean, and its proof uses induction and no_zero_div.
58. I named no procedure when I called the crossing close to tautological, so that claim is withdrawn.
59. 1/(1/0) evaluates to 0 under the projective line’s rules; that is a comparison with another model, not something the framework must reproduce.
60. Reproducibility: rigor/README.md:31 lists only Python 3, but pl_verify needs sympy (CI installs it).
61. The propagation-logic repo also needs sympy and does not run on a stock Python.
62. Stale copy: propagation-logic says 85 carriers in 9 sections; framework says 125 in 17.
63. The logic repo reads as an older snapshot of framework/carriers.
64. Optional comparisons, not requirements: the mix (ac, ad + bc) has the same multiplication table as dual numbers a + bε with ε·ε = 0, and back_fwd has the same statement form as the forward and reverse-mode agreement (Wengert 1964, Linnainmaa 1970).
65. Your README already names dual numbers.
66. The framework does not need to reproduce these models; naming them only shows readers where outputs agree.
67. PL-LEAN builds on Lean 4.36.0.
68. I audited all 617 PLC declarations myself with collectAxioms: the only ones carrying an axiom are 25 compiler-generated injEq lemmas (propext), which your README already notes.
69. No sorry, admit, native_decide, unsafe, extern or set_option outside the planted files.
70. Lean accepts back_fwd, tape_sweep, backQ_rateQ and Ring.sound with no axioms, and the C, Lean and Python benches agree on 300 random graphs, with the division bench matching the textbook quotient rule 300 of 300.
71. The rigor method (sealed kill lines, planted faults, tiers, a hash-chained ledger) has the same parts as preregistration: predictions sealed before data, and a log.
72. The paradox and matrix gates print KILLED results (M3, M5) in their output.
73. (3, 5) × (2, 7) gives the pair (41, 31), reading 10 = (−2)(−5), matching hand arithmetic.
74. x/(x·x) at 3: value 3/9 and rate −9/81, that is 1/3 and −1/9, matching my exact-fraction code.
75. x·x·x at 2: rate 12 both forward and backward, matching my exact-fraction code.
76. 1/(1/x) at 3: value 3, rate 1.
77. At 0 it refuses at the inner node.
78. x/x at 0: refused, as the field rule that 0 has no inverse requires.
79. PL-LEAN check.sh: all green, exit 0 (build, audit, gate, toll check, ring tests, benches in Lean, C, C under UBSan and Python, plants).
80. rigor check.sh: instruments 8 of 8, word and id lints, revisions, paradox gate, matrix gate, Lean auditor gate with all plants, forge meta-gate, all passed.
81. It stopped at pl_verify because sympy is not installed here.
82. The last four lines (shlint, projlint and their plants) pass when run by hand.
83. framework tools/check.py: 25 of 29 checks as recorded, including the one-file Lean, kernel PROCESS, opengine, modal, modal slash, workbook, modus, eastern, arithmetic and teaching.
84. The other 4 stopped at the missing sympy.
85. propagation-logic: library_verify.py and tests/run.py both stop at the missing sympy.
86. Lean’s download host was blocked here, so I installed the same 4.36.0 release from Lean’s GitHub releases.

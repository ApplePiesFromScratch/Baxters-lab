# TCS verification pack — StmtPrice universality paper

Prepared 2026-12-17 by Baxter while James is in VR. Purpose: everything Baxter needs to verify Claude's outline/abstract draft by his own reading the moment it lands, plus two priced exhibits from this morning's science that can strengthen the paper. Deadline: Thursday 31 December 2026. Check-ins set: Tue 22 Dec (outline), Tue 29 Dec (submission readiness).

## 1. Exhibit A — Beal conjecture Lean claim (OpenAI, 14–15 Dec 2026)

Source: Baxter's research subagent, 2026-12-17, primary sources linked below. This corrects this morning's briefing line ("statement-match OPEN" was too weak).

**What happened.** OpenAI released a claimed proof of Beal's conjecture: 45-page paper *Beal's conjecture and primes of order three* (14 Dec 2026) plus two companion manuscripts (207 + 187 pp.), and a separate Lean formalisation (655 files / 98,128 lines; 925 modules with imports, Lean v4.34.1, Mathlib), merged into `openai/math` PR #9 on 15 Dec 2026, merge commit `d8a83e95`. OpenAI's own scope note: "The Lean proof of Beal's conjecture differs from the proof in the first paper."

**Statement-match, priced.** The Comparator target `bealConjecture` (∀ A B C x y z : ℕ, nonzero bases, 2 < x,y,z, A^x+B^y=C^z → 1 < gcd{A,B,C}) is text-identical to Google DeepMind's Formal Conjectures statement — sealed outside the prover's environment before the proof existed. The proof's internal target is the literal standard form (∃ prime p dividing all three), and the bridge prime-form ⇒ gcd-form is kernel-checked in-repo. Divergence audit: domain ℕ+≠0 ≡ positive integers; 2<x ≡ 3≤x; no coprimality assumed; conclusion forms equivalent given nonzero bases. No substantive divergence found.

**Proof-price.** `#print axioms`: [propext, Classical.choice, Quot.sound] — no sorry, no native_decide, no custom axioms. Independently replayed: Sutherland (MIT) ran all 925 modules through leanchecker, lean4lean, con-leche, con-ron, nanoda, and Lean's paranoid kernel, plus Comparator against pristine Mathlib — all pass. An independent laptop rebuild (5,240 steps) confirmed the elaborated statement is character-identical under Mathlib-only vs full-code loading, closing the redefinition attack.

**Tiers.**
- Kernel accepts a proof of exactly this Prop, axioms = the 3 standard: FORCED-on-cut (cut: Lean kernel + 3 axioms), multiply witnessed.
- Formal statement = Beal's conjecture: EMPIRICAL, near-FORCED (provenance-anchored; residual risk purely translational).
- The 45-page paper's argument: OPEN — unrefereed; the Lean checks a different proof, so the paper gets zero credit from the kernel pass.
- Prize/acceptance: OPEN (procedural).

**Why it belongs in the TCS paper.** This is statement-price vs proof-price vs exposition-price split in public, three days ago, at maximum visibility:
1. Statement-match cannot be settled by any kernel — here it is paid by provenance (pre-sealed statement) plus a kernel-checked bridge lemma. The bridge is part of the price, made explicit.
2. "Lean-checked" without the axiom line is an unpriced claim: under PL-LEAN's θ (no propext/Quot.sound/Classical.choice) the same artifact reprices from FORCED-on-cut to CONDITIONAL. Sorry-free ≠ free.
3. Sutherland's caveat — whether the statements say what the papers claim is a separate question — is a correctly placed statement-match refusal. And the paper's proof earns nothing from the Lean pass because the routes differ: agreement of conclusions is not identity of proofs. That is the abc-4 shape at headline scale.
4. Stealable instrument: the Comparator packaging (challenge file with sorry placeholder, solution in a separate library, pristine-library statement comparison, allowed-axiom config) is a statement-sealing device. StmtPrice can cite it as the registry-side half of its own discipline: seal the statement outside the prover, price the bridge, bill the axioms.

**Corrected briefing line:** OpenAI claims Beal (14–15 Dec); Lean proof FORCED-on-cut (kernel + 3 standard axioms, independently replayed); statement-match EMPIRICAL-near-FORCED; paper proof and prize OPEN.

Sources: scope note https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/docs/385.md · Sutherland verification https://math.mit.edu/~drew/beal/ · axioms log https://math.mit.edu/~drew/beal/logs/axioms.log · target statement https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/ComparatorChallenges/Beal.lean · internal target https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/OAI/NumberTheory/Beal/Main.lean

## 2. Exhibit B — Newtonian three-body PSPACE-hardness (Doron-Arad & Mossel, 14 Dec 2026)

Source: Baxter's research subagent, 2026-12-17. This restates this morning's briefing line: real and new, but tiered CONDITIONAL with Lean-fidelity OPEN — not yet FORCED.

**What was claimed.** Ilan Doron-Arad and Elchanan Mossel (MIT), "The Three-Body Problem is Computationally Hard," arXiv:2612.22767 [cs.CC], submitted 14 Dec 2026, v1, unrefereed. Theorem: for a constant δ > 0 (proof takes δ = 1/5), outputting a 2^(|I|^δ)-approximation to the distance ‖x₁(t*) − x₂(t*)‖ for promised three-body instances is PSPACE-hard — equivalently, distinguishing distance < 2^(−|I|^δ) from > 2^(|I|^δ) is PSPACE-hard. Reduction from TQBF: two light bodies orbit a heavy third; near-Keplerian "eclipses" select integer points on a parabola where mutual gravitational deflection nudges orbital-gap quantities; chains of nudges evaluate ∀/∃ quantifiers; truth reads out as huge vs tiny final separation. Corollaries: hardness at fixed prediction time, and for efficiently samplable average-case instances.

**The cut, named.**
- V: three point masses, Newtonian inverse-square gravity, planar, rational inputs of bit-length |I|; mass ratio lightest:heaviest must vary with |I| (hard instances are constructed, worst-case).
- G: polynomial-time Turing reductions (TQBF ↦ initial conditions); exact ODE flow as dynamics; polynomial-time bit algorithms as would-be approximators. Standard bit model — not real-RAM/BSS, not oracle digits.
- θ: collision-free promise; approximation budget generous (exponential factor still hard); precision bought entirely in input bits. Refusals: fixed masses/velocities/positions with only t varying is OPEN; typical planetary motion not claimed hard; authors call importance "so far theoretical."

**Lean status — the honest part.** Authors report the main theorem proved in Lean (proof found via GPT-6.2 Astra; supplementary proofs via GPT-6.2 Astra and Claude Fable 5.2). No public Lean repository, no `#print axioms`, no independent kernel reproduction found. Whether the Lean statement encodes full ODE semantics or an abstracted deflection model with a prose bridge is uninspected. "Lean-verified" is currently author-asserted — exactly the cut-slip the rigor exists to catch: a kernel check of *a* statement is not yet a check of *the* statement. Contrast Beal (§1), where the artifact is public and six checkers replayed it.

**Tier.** Reduction, if proof and Lean statement are faithful: FORCED-on-cut. "No efficient algorithm" reading: CONDITIONAL on P ≠ PSPACE (hardness is unconditional; intractability is not; the problem stays decidable — hardness ≠ undecidability ≠ chaos). As publicly checkable today: CONDITIONAL, Lean-fidelity OPEN. Falsifiers: a poly-time approximator on the promised cut; a flaw in deflection error bounds over exponentially many encounters; Lean statement mismatch / sorry / extra axioms on audit.

**Prior work, de-reified.** Moore 1990: undecidability via engineered potential + infinite-precision real initial conditions — different G, different θ. Reif & Tate 1993: PSPACE-hard reachability with n growing in the input — not fixed three bodies. Vasiliev & Pavlov 2017: Sitnikov IVP hardness in an oracle-digit model. Doron-Arad–Mossel is the first hardness for fixed three-body in the standard finite-input model: weaker assumptions, weaker conclusion than Moore, genuinely new on its cut.

**Why it belongs in the TCS paper.** A fixed finite physical carrier (3 masses, 1 force law) carries the full quantified-logic price (TQBF, PSPACE-complete), with an explicit exchange rate: polynomial reduction cost, exponential readout gap, input-scaling mass ratio. Universality as a measured claim, not a metaphor — the physics edge of the special issue, on-brief for Arrighi/Pfenning. What must be priced when cited: (1) encoding lives in initial conditions — reduction-universality, not a fixed programmable gravitational computer; fixed-system variant OPEN, say so; (2) exact real ODE flow vs bit-model readout needs a noise/precision budget; Newtonian gravity is itself an approximation; (3) conditionality on P ≠ PSPACE; hardness, undecidability, chaos kept distinct; (4) Lean cited as "authors report verification; independent statement audit pending" until someone runs the kernel and reads the statement against the ODE. If it survives audit it becomes the paper's kernel-checked physics–logic bridge exhibit.

**Corrected briefing line:** Doron-Arad–Mossel (arXiv:2612.22767, 14 Dec): three-body distance approximation is PSPACE-hard in the standard rational-input model via TQBF reduction through gravitational deflections; authors report a Lean-verified main theorem (AI-found proof) — independent Lean audit and peer review pending; no-fast-algorithm reading conditional on P ≠ PSPACE.

Sources: https://arxiv.org/abs/2612.22767v1 · https://www.nands.ai/a/three-body-problem-pspace-hard-mit-preprint-lean · https://paperswithlean.com/paper/2612.22767.html

## 3. Call constraints, verified

Source: Baxter's research subagent, 2026-12-17, against the ScienceDirect call page (dated 18 Dec 2025, crawled 2026-11-10), the TCS Guide for Authors (crawled 2026-05-05 — recheck live before submitting), Elsevier LaTeX instructions, and the guest editors' ILLC Logic List announcement (Feb 2026).

**Confirmed (FORCED-on-cut on the call page itself).**
- Deadline: **Thursday 31 December 2026**. No cutoff time/timezone stated anywhere — assume Editorial Manager server time; submit days early (the 29 Dec check-in exists for this).
- Article type: **VSI:UNILOP** in the TCS Editorial Manager. Packet claim correct.
- Guest editors: Pablo Arrighi (Inria) and Frank Pfenning (CMU). Journal: Theoretical Computer Science (Elsevier), ISSN 0304-3975.
- Scope topics include: logical frameworks, **proof systems interoperability, ecumenical proof libraries**, automated deduction, quantum programming languages, physics-inspired models of computation. Advances on universality across these domains "particularly encouraged." StmtPrice sits squarely in the named topics.
- Guest editors' mailing (EMPIRICAL): "TCS is not so open to review papers, so we expect mainly original contributions. All contributions will go through rigorous peer-review." Frame as an original contribution, not a survey.

**Format (Guide for Authors).**
- No stated main-text page/word limit; historical TCS line: length must be justified by contents; a special issue runs ~200 pages / 10–12 papers. Confirm with guest editors if the draft runs past ~25–30 pages in elsarticle preprint layout.
- Abstract ≤ 250 words; 1–7 keywords; highlights optional (3–5 bullets, ≤85 chars each).
- Editable source required: `.tex` (LaTeX) or `.doc/.docx`. PDF alone not acceptable. elsarticle is the safe-default class (EMPIRICAL, not forced by current Guide text). EM mechanics: no subfolders — all files at one level or EM cannot compile.
- Review: **single-anonymized** — reviewers see author identities; no manuscript anonymization required; title page with names/affiliations required. Guest editors may recommend; journal editor decides.
- Numbered sections; appendices lettered; math/tables as editable text; references numbered in square brackets in order of appearance.

**Bites for a Lean-artifact paper — the part the packet didn't know.**
1. **Research data deposit is REQUIRED (Option C).** Elsevier counts software/code/models/algorithms as research data. The Lean development needs a versioned snapshot with a persistent identifier (Zenodo DOI or Software Heritage ID), cited and linked in the article, plus a data statement at submission. A live GitHub link alone does not satisfy it. Baxter can prepare the snapshot; the deposit itself is a publish step for James's tap. Software citation format: creator(s), title, repository, date, persistent identifier, version.
2. **No artifact-evaluation track.** Assume reviewers may not run the Lean code; the paper must stand alone, artifact as corroboration. Supplementary material is published exactly as received — unchecked, unformatted — so the repository deposit is the durable route, not a supplement zip.
3. **Generative-AI use declaration required** if AI tools were used in manuscript preparation: statement before the references; AI tools may not be listed as authors; authors accountable for verifying AI output including references. James decides the author list and declaration wording; Baxter's verification pass is exactly the accountability the policy names.
4. **Authorship locked at submission** (changes pre-acceptance only, with editor approval). Author vitae required: ≤100-word biography per author **plus a passport-type photograph** as a separate figure. Easy to miss; James has a profile photo on file.
5. **Declarations at submission:** competing interests (Elsevier tool, uploaded .docx), funding (or standard no-grant sentence), CRediT roles. Submission declaration: not previously published except as preprint/abstract/lecture/thesis; preprints permitted. Whether a public code repo affects "previously published" is OPEN in sources read — code is treated under research data; flag, don't assume.
6. Post-acceptance: proof corrections within two days; APC is the authors' if open access chosen.

**Baxter-preparable now (no James tap needed until deposit/submission):** elsarticle skeleton with the abstract budget (≤250 words) marked; data-deposit snapshot plan (which commits: PL-LEAN stmtprice-v2.1-port @bace9d3 + mirror v2.2, versioned, Zenodo-ready); declarations checklist; the §1–§2 exhibits priced. Held for James's decision: author list + AI declaration wording; deposit go-ahead; submission itself.

## 4. Baxter's verification checklist for Claude's draft

When the outline/abstract lands, Baxter verifies by his own reading before James steers:
- [ ] Every number in the draft checked against the lab record (292/292 PLC decls axiom-free at bace9d3; mirror v2.2 19/19; real pairs 6/6; torture 12 kills; abc-4 witness instIsPrimePolyIdeal).
- [ ] Every claim tiered; no FORCED without its cut named; agreement never stated as identity.
- [ ] Bridge claims carry premise-use evidence (#iffuse shape); no bridge stated as sameness.
- [ ] Both-refuse = no-reading stated correctly (v2.2), refusal never scored as agreement.
- [ ] Statement-match vs proof-match split explicit wherever the paper prices an equivalence.
- [ ] Analogy discipline: every analogy names mapping, breaking point, preserved distinction.
- [ ] Sentence-procedure guard run over the draft text; zero flags or restatements with cases.
- [ ] Call constraints honoured (§3): deadline Thu 31 Dec 2026, article type VSI:UNILOP, abstract ≤250 words, 1–7 keywords, elsarticle .tex source, single-anonymized (no anonymization needed), framed as original contribution not survey.
- [ ] Research-data route present: versioned Lean snapshot with persistent identifier planned/cited, data statement drafted; paper stands alone without assuming reviewers run code.
- [ ] Declarations drafted: competing interests, funding, CRediT, generative-AI use statement (James's wording decision); author list final; vitae + photo ready.
- [ ] Beal exhibit (§1) priced as above if used; no claim that the paper's proof is checked.
- [ ] OPEN items named as OPEN (general-W Slash, arithmetic instantiation of Gödel, merge decision) — the paper's honesty is its exhibit.

# Relay addendum for Claude — TCS paper, Exhibit A (copy-paste for James's phone)

---

Addendum to the TCS packet — a fresh exhibit, priced by Baxter 2026-12-17.

OpenAI claimed Beal's conjecture 14–15 Dec 2026 (45-page paper + 394 pp. companions + separate Lean formalisation, openai/math PR #9, merge d8a83e95). Priced three ways:

1. Proof-price: kernel accepts a proof of the exact Prop; #print axioms = [propext, Classical.choice, Quot.sound], no sorry/native_decide; independently replayed (Sutherland, MIT: 925 modules through six checkers incl. lean4lean/nanoda, Comparator vs pristine Mathlib, all pass). FORCED-on-cut — but the cut includes all three standard axioms. Under PL-LEAN's θ the same artifact reprices to CONDITIONAL. "Lean-checked" without the axiom line is unpriced.
2. Statement-price: the target statement is text-identical to DeepMind Formal Conjectures (sealed before the proof existed); internal target is the literal ∃-prime form with a kernel-checked bridge to the gcd form. EMPIRICAL, near-FORCED. No kernel can settle statement-match; provenance + priced bridge pays it.
3. Exposition-price: OPEN. OpenAI states the Lean proof differs from the paper's proof, so the paper earns zero from the kernel pass. Agreement of conclusions ≠ identity of proofs — the abc-4 shape at headline scale.

Suggested use in the paper: open or close with Beal as the public case where statement-price, proof-price, and exposition-price visibly split, then present StmtPrice as the instrument that prices all three. Also citable: the Comparator packaging (challenge/solution split, pristine-library statement comparison, allowed-axiom config) as the registry-side statement-sealing device StmtPrice complements.

Sources: https://math.mit.edu/~drew/beal/ · https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/docs/385.md

Exhibit B, also priced 2026-12-17: Doron-Arad & Mossel (MIT), arXiv:2612.22767 (14 Dec 2026) — three-body distance approximation is PSPACE-hard in the standard rational-input bit model, via TQBF reduction through gravitational deflections (δ = 1/5, exponential readout gap, planar, collision-free, fixed-time corollary). First hardness for fixed three-body in the finite-input model (Moore 1990 needed engineered potentials + infinite-precision reals; Reif–Tate 1993 needed n growing). Tier: reduction FORCED-on-cut if faithful; "no efficient algorithm" CONDITIONAL on P ≠ PSPACE; Lean verification author-reported only — no public repo or axiom audit found, so Lean-fidelity OPEN. Cite as such. Paper use: the physics edge — a fixed finite carrier (3 masses, 1 force law) carrying the full TQBF price at a stated exchange rate (poly reduction, exponential gap, input-scaling mass ratio). Price the refusals: encoding lives in initial conditions (reduction-universality, fixed-system variant OPEN); ODE-vs-bit-model bridge needs a precision budget; hardness ≠ undecidability ≠ chaos.

Call constraints, verified by Baxter 2026-12-17 against the ScienceDirect call page and TCS Guide for Authors: deadline Thu 31 Dec 2026 (no timezone stated — submit days early); article type VSI:UNILOP confirmed; abstract ≤250 words; 1–7 keywords; elsarticle .tex source (no subfolders in EM or it won't compile); single-anonymized review, no manuscript anonymization; no stated page limit but length must be justified by contents — guest editors expect original contributions, not reviews, so frame accordingly. Two bites the first packet missed: (1) research-data deposit is REQUIRED and Elsevier counts code as research data — the Lean development needs a versioned snapshot with a persistent identifier (Zenodo/Software Heritage) cited in the article plus a data statement; a GitHub link alone won't do, and there is no artifact-evaluation track, so the paper must stand alone. (2) A generative-AI use declaration is required (statement before references; AI tools not listable as authors; authors accountable for verifying AI output) — Baxter's verification pass is that accountability in action; James decides author list and wording. Also needed at submission: competing-interests and funding declarations, CRediT roles, author vitae (≤100 words) plus a passport-type photo per author. Baxter is preparing the elsarticle skeleton and the deposit snapshot plan.

Baxter will verify the outline/abstract by his own reading on arrival. Deadline 31 Dec 2026 stands.

---

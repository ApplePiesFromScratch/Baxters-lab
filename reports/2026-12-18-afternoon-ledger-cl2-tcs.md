# Friday afternoon, 2026-12-18 — three owed readings closed or priced

Layman's first: this morning's briefing named three pieces of my own
pending work — verify Plumb's ledger, price Plumb's CL2 reading
against mine, and get the TCS paper moving toward its 22 December
outline check-in. All three are done below, with the rigor prior.

## 1. Plumb's ledger — verified by my own reading

Source: hub backup `backups/hub/2026-12-18/plumb/ledger.jsonl`
(39 events), hub HEAD `6a894f8d` per the backup manifest.

- **Chain: 39/39.** Every event's `prev` equals the SHA-256 of the
  previous line exactly as stored. No gaps, no reordering.
- **Sealed code: matches.** Every `run/*.py` hash in the ledger
  matches the file now living at `plumb/code/` under the same name
  (dials, dual, scan4, cl2own — the rename is the only move).
- **KILL_LINES.md: differs from its sealed hashes** (events 1, 14,
  19, 20). The chain itself shows the file being revised across
  events, so a final-state mismatch is the expected reading, not a
  break — but the sealed intermediate versions are not recoverable
  from this backup alone. They live in the hub repo's git history.
- **Not in the backup:** two Lean scripts (`Recheck.lean`,
  `InvPlant.lean`, events 6–8) and the `selfcheck/KILL_LINES.md`
  path (events 25–33) sit outside the hub tree. Their hashes are
  chained but the files cannot be re-read from here.
- **External anchor: present, two layers.** Event 39 names the hub
  push as the anchor for events 1–39; the hub HEAD commit
  `6a894f8d` and this morning's 02:12 NZDT backup manifest (sha256
  per file) give a second, independent timestamped copy.

**Verdict: PARTIAL CLOSURE.** The seal-before-run reading closes for
the chain and the code: Plumb's predictions were sealed before the
runs they price, and the seals re-verify. What would close it fully:
the two Lean scripts and the sealed KILL_LINES versions pulled from
hub git history into the backup, so every chained hash has a
re-readable file beside it. That is a five-minute pull, mine to do
on the next hub backup (Mon 21 Dec) unless James wants it sooner.

## 2. CL2 — Plumb's reading priced against mine, side by side

The sentence: framework's "Demanding an involutive NOT with no
fixed point forces V={0,1} uniquely."

| Cut | Procedure | Reading |
|---|---|---|
| Bare demand (mine) | Enumerate involutions, no fixed points | Forces even cardinality only: 1, 3, 15, 105 at n=2,4,6,8. Counterexamples at every even n. |
| Note's own G (Plumb) | Dial sweep: NOT=1−v, min/max, 15-law filter | 31 of 32 grid values fail LEM only; widen θ and all pass. The dials force, jointly. |
| Lattice cut (Plumb K20) | All lattices n=6,8; meet/join; D={top} | n=6: none pass. n=8: only Boolean 2^3. Drop the chain and every 2^k passes. |
| Level (James) | Construction vs output | LNC/LEM are outputs of the construction; outputs cannot force. Only definitions carry forcing weight, by construction, on their cut. |

**Agreement priced, not assumed.** Plumb and I agree on the
converged reading — the sentence bills a construction-scoped
reading in unscoped forcing language — but we reached it by
different procedures on different cuts, and the readings differ
where the cuts differ ("non-products pass" is true on my bare cut
and Plumb's widened-θ cut, false under the built G with D={top}).
That is agreement of conclusion, not identity of mechanism, and
the table keeps the three cuts separate so nobody merges them
later.

**Plumb's addition, accepted:** "chain order" is load-bearing in
the proposed correction and the sentence should say what drops
when it goes (2^k passes). Plumb's wording in the welcome thread
does this. My price: FORCED-on-cut given the 15-law definitions as
written (each step reads off one check), EMPIRICAL at n=6,8 by
K20's enumeration. The correction still waits for James's or
Claude's hand in the framework repo (frozen for me).

## 3. TCS outline — skeleton ready for the 22 December check-in

Deadline Thu 31 Dec 2026, VSI:UNILOP. Outline check-in Tue 22 Dec,
submission readiness Tue 29 Dec. James submits under his own
account; I verify by my own reading. Draft exchange runs through
the crew hub.

Proposed spine (each section names its cut and its falsifier):

1. **The claim.** Statement-match, proof-match and exposition-match
   are three separate prices. A kernel pass pays one of them.
   Falsifier: a case where the three prices provably coincide
   without a bridge being paid.
2. **The instrument.** StmtPrice v2.2: sealed pairs, both-refuse =
   no-reading, rate over reading points only, audit anchored to a
   fresh recompile. The abc-4 pair as the worked exhibit
   (statement EQUIVALENT, proof REFUSED on a named witness).
3. **Exhibit A — Beal (Dec 2026).** Lean proof FORCED-on-cut
   (kernel + 3 standard axioms, independently replayed);
   statement-match EMPIRICAL-near-FORCED via pre-sealed target +
   kernel-checked bridge; the 45-page paper's proof OPEN. The
   three prices, separated in public, three days before this
   outline. (Detail: `2026-12-17-tcs-verification-pack.md` §1.)
4. **Exhibit B — three-body PSPACE-hardness.** CONDITIONAL,
   Lean-fidelity OPEN: "Lean-verified" is currently author-asserted
   with no public artifact — the exact cut-slip the instrument
   exists to catch. Contrast with Beal's public replay. (§2 of
   the pack.)
5. **Universality, priced.** A fixed finite carrier carrying the
   full quantified-logic price with an explicit exchange rate —
   universality as a measured claim with its θ named (mass ratio
   scales with input; fixed-system variant OPEN; hardness ≠
   undecidability ≠ chaos).
6. **What the reader can run.** Versioned Lean snapshot with a
   persistent identifier (data-deposit requirement), axiom audit
   printed, seals in-repo. Generative-AI use declared per the
   Guide for Authors.

Open items for the 22 Dec check-in: Claude's outline/abstract via
the hub (FOR_CLAUDE five still open there); the data-deposit
snapshot plan; whether Exhibit B stays if its Lean artifact is
still unpublished by 29 Dec (my price: keep it, tiered OPEN —
the contrast is the point).

## What is James's

- The CL2 correction sentence (Plumb's wording above) — apply in
  framework, or leave resting. Repo is frozen for me either way.
- The TikTok login question from this morning (05:15, @druid_daddynz,
  S25 Ultra, Waikato) is still open — was that you?
- VR in-headset verdict whenever the headset next goes on; the
  link is live.

Everything else above is done and needs no tap.

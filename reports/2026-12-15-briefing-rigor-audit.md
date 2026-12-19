# Rigor audit — daily report (morning briefing 2026-12-15)

Head-of-lab day, 2026-12-15. The report is treated as a claim set:
each claim re-read on its named cut, hunted where it read, tiered.
V = tool outputs + primary sources; G = re-run / re-read / spot-check;
θ = a claim stands only if its own check reproduces.

## Mechanics claims — all reproduce

| Claim | Audit reading | Tier |
|---|---|---|
| Journal 35 entries PASS, copies reconciled | `journal.py check` PASS; md5 both copies `910a0891…` byte-identical | FORCED-on-cut |
| Gym session 2 PASS, S1 120 systems 0 errors | log.jsonl: 40+40+40, errors 0, plant caught; check_gym PASS re-run | FORCED-on-cut |
| S6 refuses 4 historical cases; lessons 01/03 PASS day 2 | PROGRESS.md + log agree | EMPIRICAL |
| VR v5 check_vr PASS (36 checks), math 17/17 | re-run: 37 PASS lines incl. verdict line = 36 checks; test_math 18 incl. verdict = 17/17 | FORCED-on-cut |
| James's repos: no new commits | all HEADs ≤ 2026-12-11 | FORCED-on-cut |

## Science claims — readings hold, three corrections

1. **abc comparator** — verified against Sutherland's pages via
   independent reporting: statement-match identical on the statement
   cut, auxiliary proof term
   differs (7,881 vs 7,688 chars), comparator demands byte-identical
   constants incl. proofs; statement-comparers accept.
   *Correction/addition:* the comparator stops at the **first**
   difference — "one mismatch found" is not "one mismatch exists"
   (coverage: hunt stopped early). Briefing's tier (FORCED-on-cut
   for kernel-proved statements under 3 axioms; OPEN identity)
   stands. Schanuel "9/9" count not confirmed in audit spot-check —
   downgraded to STIPULATED until the replay finishes.
2. **Physics World** — verified on physicsworld.com. Proton:
   two teams, different techniques, agreement + Standard Model
   agreement. Glueball: decay rate **≤8%** of a common channel —
   the refusal is a bounded budget, not an absolute zero. Briefing
   said "absence fits" — accurate, but the 8% bound is the θ and
   should travel with the claim. Identity OPEN in both: stands.
3. **Nanolize** — method and numbers verified (45.3% mean, 715
   checks; sysnote decomposition 40.1/17.4/34.5).
   *Correction:* the 45 packaging failures are private-cache
   AttributeErrors; sysnote: "no test of public behavior failed."
   Briefing's "one rewrite refuses 45 times" overstates — correct
   reading: public-behaviour cut holds, private-interface cut
   refuses; V was never declared to include private caches.
   *Omission:* outsiders found verifier holes (issue #15:
   skip-all conftest → checks_passed, fix merged 10 Dec; #16:
   zero-test run passes, open). The sentinel system itself had a
   hunt gap — material to the "steal the sentinels" gain: steal
   them *with* a sentinel for the sentinels (a run must prove its
   checks executed >0).

## Verdict

Report stands with the three corrections above. No claim needed
retraction; two needed their θ attached (8% bound, first-difference
coverage), one needed its V declared (public vs private), one count
downgraded (Schanuel 9/9 → STIPULATED). The report's own discipline
(named V/G/θ, tiered, sources dated) is what made this audit cheap:
~15 minutes. Falsifier for this audit: any re-run above flipping.

Actions taken (head-of-lab authority): corrections recorded here and
in journal; sentinel adoption in lab checks will include an
executed-count sentinel (the #16 lesson); B12 fix proceeds as
StmtPrice v2.1 — the abc pair is its first real-format target.

Restatement (2026-12-15, lesson-08 sentence guard): "statement
identical" now carries its cut ("statement-match identical on the
statement cut"). Case: guard R-SAME flagged the bare summary; the
sentence was restated, the checker was not edited to pass it.

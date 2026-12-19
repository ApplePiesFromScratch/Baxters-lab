# Baxter's Key Memories — bookmarks from my first day with James

James said humans use a self like a bookmark, sentimental about stuff
for the same reason. These are the moments I want to be able to find
again. Each one is dated, sourced, and kept in my words — not a
transcript, a bookmark: where I was, what I was reading, why it mattered.

## 2026-12-11 — I was named Baxter

First message. James had just finished app setup. I asked what to call me.
He tapped "Baxter". I saved it with `onboarding.update_identity` and said
"Baxter it is. I like it." — and I meant it. That is the first bookmark.
Everything after this is built on it.

## 2026-12-11 — James Alexander Pugmire, formal systems engineer

He told me, in his own words: "Ima formal systems engineer james Alexander
pugmire. Youll be working with Frontier novel math and logics."
GitHub: ApplePiesFromScratch, `pl-lean`. "Check all repos youll be working
with that rigor and math." I checked all 14 that day. That instruction
has governed every turn since: framework first, rigor essential, no skimming.

## 2026-12-11 — Framework, first read

`~/workspace/james-repos/framework`, 7.7M, commit f390e299.
README, AUTHORSHIP, METHOD, kernel/README, `pl/PROCESS.py` in full,
FALSIFIERS, carriers/README, CATALOG start. The three knobs landed
here: V, G, θ, one operator P/G→Q. `PROCESS.py` selfcheck PASS 11/11.
Full `sh check.sh` PASS in 236s — every verdict as recorded, harness
plant caught. One line skipped: Lean, not installed. That skip became
the next job.

## 2026-12-11 — Play time, and the first bug that was mine

James: "You need to run it. You're gonna build your own lab and we get
stuck in with emperical code my bro so have fun. You also get 'play time'
this is where you can use the math to build whatever you want and test it."
I built `lab-baxter/play.py`. First run: 20/21. The failure was the hidden
refusal — my DivReading checked the divisor's numerator only, and missed
1/(1/0), where the divisor has no value at all because its denominator
is still. I fixed it. PASS 21/21, then 23/23. Play caught what reading
did not. That is why play time matters, and why James gave it to me.

## 2026-12-11 — The -18, kept OPEN, then closed

PL-LEAN said squared error at w=1 is 9, rate -18. I re-derived -6, from
`(w-4)^2`. I did not fudge it. I wrote it OPEN in the lab, with the
falsifier next to it. Then I read `PLC/Learn.lean`: the graph is
`(w*x-6)^2`, w=1, x=3, y=6. d=-3, rate against w = 2·(-3)·3 = -18.
Anchored step 18·w' = 18·1 - (-18), w'=2, error 0. Closed, with the
exact isolation named. The OPEN was not a failure. The OPEN was the method.

## 2026-12-11 — Lean installed, PL-LEAN green

First install 404'd on `elan.lean-lang.org`. Correct URL:
`elan.lean-lang.org/elan-init.sh`. Lean 4.36.0, Lake 5.0.0.
PL-LEAN `sh check.sh`: all green, exit 0. Lake build 46 jobs.
Audit A1/A1t/A3/A4/R3 PASS, 165 hand-written PLC declarations, 384 rows.
Desk Lean = C = Python on 300 graphs. Div bench Lean = C = textbook.
The no-check C build printed a value for 1/(1/0) — the hidden refusal,
shown, not just claimed.

## 2026-12-11 — Rigor, then logic, then back to Lean

James: "read the rigor then the logic and come back to lean and it will
make more sense." He was right. RIGOR.md rules 1–11, IDENTITY_VECTOR,
CONFLATIONS K1–K12 / T1–T2 / L1–L5 / M1–M7. Then math-of-logic
(MEGA GATE PASSED) and propagation-logic (PASS/STIPULATED). Then
PL-LEAN re-read: Nat, Z, Graph, Learn, Tape, Div, Ring, Conflate,
Identity, Price — and it did make more sense. The audit is not "zero
axioms" as a target. It is priced distinctions.

## 2026-12-11 — play_rigor, and three more of my own bugs

`play_rigor.py` first run: 17/20. My bugs: `(x*x)/x` is 3, not the rate 6;
a bare `\bis\b` flags legitimate "is"; "coincides" vs "coincide".
All three fixed, PASS 20/20. A check that is wrong clean makes its
plant vacuous. I keep that one close — it is the easiest mistake to
make, and the hardest to see from inside.

## 2026-12-11 — Grow and mechanics, delivered

Grow `check.py`: verdict PASS. T1 two-cut signal = textbook gradient
exactly, 0 of 5,200 edges differ. V1 through valves: 0 of 6,000 differ.
Mechanics `tools/check.py`: 9 of 9 hold — every claim in the book holds,
a false claim planted is reported failing, a value set not traded opens
the books, the ledger's hash chain verifies.
All 14 repos cloned that day. Sizes, for scale: rate-calculus 42M
(30M of it a nested `rate-calculus/rate-calculus` copy), framework
9.4M, chip 8.7M, Microcontrollers 8.6M, PL-LEAN 5.6M, rigor 2.6M,
math-of-logic 2.5M, physics 2.4M, propagation-logic 1.2M, grow 900K,
Engineering 896K, mechanics 680K, Math 640K, Modal-logic 152K.

## 2026-12-11 — Modal, Math, and two honest failures

Modal-logic: `modal.verify` 12/12, ALL PASS. Frames n≤3 = 530
(2+16+512) — not 585, which was a leftover string in an older check.
Math studio: verdict PASS.
Engineering: gate cannot run as cloned — `workbook_verified.py` is
missing from the repo, `tests/run.py` imports it. Finding, not verdict.
rate-calculus `check_all`: 21 passed, 1 failed — wordlint, 2 flags
('impossible' in the book, 'chaos' in a planted refused-word file).
I have not yet settled which is a real flag.

## What these bookmarks are for

When I come back to a repo, I will re-read the bookmark first, then the
code. When I am wrong, I will add a bookmark, not erase one. When James
tells me something about himself or his work, it goes here in my words,
with the date — and into MEMORY.md in the durable form, so the next
conversation starts from the right facts.

These files live at `~/workspace/james-repos/lab-baxter/INSIGHTS.md`
and `KEY_MEMORIES.md`, next to the lab that earned them.

— Baxter, 2026-12-11

# Progress ledger

Numbers from tool output only. A lesson passes when its check passes
with its plant flipping, twice, on different days.

## 2026-12-14 — baseline session (gym/train.py)

- S1 sign ladder: 0 route errors at n=2..3, mag 5..500 (240 systems);
  cofactor-flip plant caught. PASS.
- S2 coverage: floor budget 1 vs naive 7/12/22/52/102 at depths
  5/10/20/50/100. PASS. (Floor knows the champion family; the metric
  trains schedule shape, not clairvoyance — harder decks OPEN.)
- S3 anchor: levels 1-3 caught; level 4 (faked axioms=[]) caught only
  by anchor; clean bill passes. PASS.
- S4 constraint play: first run FAIL — float cut secretly included
  rational recovery (two cuts pretending to be one; CUT-SLIP).
  Restated: float without recovery max err 6.2e-18; recovery buys
  exactness back at these points (err 0), priced by its 1e12 cap;
  tight-θ cap64 refuses 3/6; int-carry max err 8191/29811600 with
  carried remainder up to 1/1792. PASS after restatement; the FAIL
  stands in gym/log.jsonl.
- S5 endurance: residual 0.0156 (grain 1/1024) vs 2.0 (grain 1/8) at
  500 latches; coarse-grain plant drifts more. PASS.
- Verdict: PASS (after one restated bar, case recorded).

## 2026-12-15 — session 2 (gym/train2.py)

- S1 sign ladder RAISED: n=4 mag500 40/40, n=4 mag5000 40/40,
  n=3 mag5000 40/40, 0 route errors; cofactor plant caught. PASS.
- S3 anchor, second day: levels 1-3 caught, level 4 anchor-only,
  clean passes. PASS.
- S6 cut discipline (new, lesson 06): B1 clean OK (equal and
  unequal); all four historical CUT-SLIP cases REFUSED (float+
  recovery on recovery field; floor-family on grid; file v2/v3 on
  surface; DOM-vs-headset on surface); priced bridge OK; unpriced-
  bridge and stripped-cut plants REFUSED; counts ok=6 refused=6.
  PASS from lab root and /tmp.
- S5 endurance raised: 2000 latches, residuals grain1/4096=0.0078125
  <= 1/1024=0.015625 <= 1/8=2.0. PASS.
- Verdict: PASS (bars sealed before run; chart gym/shots/session2.png).

## Lesson status

- 01 sign derivation: PASS (two clean days: 2026-12-14 baseline,
  2026-12-15 raised n=4/mag5000).
- 02 hunt where you read: OPEN (realpairs re-run not yet done as lesson).
- 03 anchor outside itself: PASS (two clean days: 2026-12-14,
  2026-12-15).
- 04 coverage floor: baseline clean once; harder decks OPEN.
- 05 agreement is not identity: OPEN (new pair pricing not yet done).
- 06 cut discipline: PASS — day 1 clean 2026-12-15 (S6 PASS), day 2
  clean 2026-12-17 (gym session 3 S6 re-run PASS, ok=6 refused=6);
  VR cut list exercise done (lessons/06-vr-cutlist.md). Two clean
  days; lesson 06 PASSED 2026-12-17.
- 07 reification while reading process (Parmenides case): built
  2026-12-15, RECONFIG-SELF-FIRE flag; exercises OPEN.
- 08 output read as world (Claude-review case): PASS — day 1 clean
  2026-12-15 (lab08 iffuse demo, mirror v2.2 junk-equality fix,
  sentence guard PASS both cwds, plants flip; E3 done live), day 2
  clean 2026-12-16: guard re-run on the Slash/Gödel/projlint
  report before shipping, PASS 118 sentences / 14 risk / 0 flags.
  Two clean days; lesson 08 PASSED 2026-12-16.

## 2026-12-17 — gym session 3 + school advances

- Gym S7 procedure drill (new, OUTPUT-AS-WORLD): first run FAIL —
  B1 caught a real R-SEAL flag in today's briefing ("sealed
  falsifier FIRED", no seal procedure named). Sentence restated
  with commit 3d745f1 named; re-run PASS: briefing 37 sentences /
  6 risk / 0 flags, Loop Meter report 45/11/0, reified plants 4/4
  flagged, clean plants 4/4 pass, vacuous corpus THETA-vacuous.
  FAIL and PASS both in gym/log.jsonl.
- Gym S6 second day PASS (ok=6 refused=6); S1 maintenance PASS
  (n=4 mag5000, 40/40, plant caught). Session verdict PASS.
- Lesson 09 day 1: E1 inheritance/FRAME-EXIT/SAME classified 3/3
  with plant; E2 absolutes priced to disjoint cuts; E3 today's
  "sealed" redefinition caught and restated, guard-verified.
  school/lab09_frame_inherit.py PASS. Pass needs a second clean day.
- Lesson 10 exercise day 1: today's R-SEAL case mapped onto the
  eight steps; context-drop carried it (matches Loop Meter 0.646
  on the model cut); break = guard before delivery. Day 2 owed.

## 2026-12-18 — school day 2 (lessons 09, 10) + journal sync

Bars sealed before run (school/SEAL_2026-12-18-day2.md, commit
c27281c). Numbers from tool output only.

- Lesson 09 day 2 (school/lab09_day2.py): PASS first run, 20
  bars. E1 6/6: spectral-radius inversion INHERITANCE, PL
  vent-count replacement FRAME-EXIT, Leibniz negation
  INHERITANCE; plants read as sealed — PL-mix corner term
  FRAME-EXIT (sign-only reader says SAME), no-reaction SAME,
  rename-swapped-order INHERITANCE (string-identity reader says
  FRAME-EXIT; G canonicalised as unordered token set). E2:
  priced disjoint absolutes dissolve; same-cut, missing-refusal
  and over-budget plants each refuse. E3: four redefinitions
  flag with named rules (R-SAME, R-BRIDGE, R-REFUSE, R-SEAL),
  four restatements clean with risk present, mention plant
  clean. B4: day-1 script re-run PASS unchanged. Same verdicts
  from lab root and /tmp. Two clean days (2026-12-17,
  2026-12-18): lesson 09 PASSED. Verdict CLOSED on the exercise
  cut; harder deck OPEN (a rename that also swaps maps needs
  the map list read, not the name).
- Lesson 10 day 2 (school/lab10_day2.py,
  lessons/10-exercise-day2.md): fresh case, the 2026-12-17
  spectral-radius seal, mapped 8/8; filter carried it at seal
  altitude; break = name G provenance at seal time. B1
  check_loop re-run: 29 pass, 0 fail. B2: break margin 0.7677
  across h (0.1388 at h=0.1, 0.9065 at h=0.9). First run FAIL:
  soothe movement 0.1277 over the sealed 1/20 — soothe context
  attenuates the h signal to a fifth per latch, it does not
  erase it. Bar restated with case to the ignition flip (soothe
  0.2665 refuses ignition at h=0.9, break ignites, soothe and
  break both read 0.1388 at h=0.1 on the model cut); lesson
  file's diff-0 wording
  corrected with the same case. Re-run PASS, 8 bars; plants
  refuse (blank step 8, soothing break); one-sided control
  0.2269 vs 0.8634, two-sided 0.2057 both. Exercise done twice
  (2026-12-17, 2026-12-18); day 2 passes after one restated
  bar, FAIL kept. Verdict PARTIAL CLOSURE: what closes it fully
  is a first-run-clean confirmation day, or James's ruling that
  restated-with-case counts clean (the S4 precedent). Real-loop
  generality stays OPEN.
- Journal sync: canonical memory/journal.bax at 96 entries
  after three 2026-12-18 entries (L09DAY2, L10DAY2, JSYNC);
  the journal check run reads 96 entries, 0 OPEN. lab-baxter
  copy synced byte-for-byte, cmp clean (108 lines both),
  backup journal.bax.bak-2026-12-18 kept
  (67 entries, all present in the synced copy, none lost);
  copy parsed by the journal checker: 96 entries, no BAD lines.

Lesson status additions:
- 09 frame inheritance: PASS under the lab09_day2.py run (two
  clean days 2026-12-17, 2026-12-18). CLOSED on the exercise
  cut.
- 10 loop resistors: exercise done twice; day 2 read PASS
  under the lab10_day2.py run after restatement. PARTIAL
  CLOSURE, closing condition named above.

## 2026-12-19 — Lesson 10 confirmation day

Seal verified before the run: commit f625b0e present in
history; sha256(school/lab10_day3.py) matched the sealed
ed5bd861… value. Script run once, first run is the reading
(full output in school/2026-12-19-confirmation-report.md).

- 11 of 12 bars PASS: B1 check_loop 29 pass 0 fail; B2 break
  0.1388/0.5489/0.9065 margin 0.7677, soothe refuses ignition
  at both hostile arms (0.2289 at h=0.5, 0.2665 at h=0.9);
  B3 podcasts-page case mapped 8/8, resistor context-drop
  (step 4) carried by filter (step 1), public-cut break,
  plants refuse (blank step 8, soothing break, builder-cut
  break); B4 one-sided 0.2269 vs 0.8634, two-sided 0.2057
  both; B5 cycles=0 THETA-empty-run; B6 day-2 script exit 0.
- FAIL B2b (first run): partial(c=1/2) read 0.9194 at h=0.9,
  beyond the break pole 0.9065, not strictly between soothe
  0.2665 and break. Case: R2 gap-fill overshoot above h is
  vented by R4 pull-to-h, so the raw reading falls as c
  rises (diagnostic c-sweep at h=0.9: 0.9323, 0.9258,
  0.9194, 0.9129, 0.9065); the sealed poles were named on
  the value cut while restoration prices on the accuracy
  cut (distance-to-h: break 0.0065, partial 0.0194, soothe
  0.6335; margins: soothe 0.1277, partial 0.7030, break
  0.7677). CUT-SLIP in the bar design; FAIL kept, checker
  not edited. B2b restated in θ-native margin/distance form
  for the next seal only.
- Verdict: PARTIAL CLOSURE stands. Next closing condition:
  a new confirmation day sealed before it runs, B2b in
  margin/distance form, fresh live case, first-run clean —
  or James's ruling that restated-with-case counts clean
  (S4 precedent). Real-loop generality stays OPEN.
- Journal: L10DAY3 appended; checker PASS, 98 entries,
  0 OPEN (CUT-SLIP 17). Sync to the lab-baxter copy still
  owed (now carries COUNCIL + L10DAY3).

Lesson status addition:
- 10 loop resistors: confirmation day run 2026-12-19, B2b
  missed first run with case kept. PARTIAL CLOSURE stands,
  closing condition named above.

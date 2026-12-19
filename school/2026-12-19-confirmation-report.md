# Lesson 10 confirmation report — 2026-12-19

Verdict: PARTIAL CLOSURE stands. The confirmation run missed
one sealed bar, B2b, on its first run. Per the seal, the miss
is kept in the record with its case, the bar is restated only
for a future seal, and Lesson 10 does not close today.
Real-loop generality stays OPEN, as sealed on day 2.

## Seal verification (before the run)

- Seal commit `f625b0e` is present in the Baxters-lab git
  history ("Lesson 10 confirmation sealed for 2026-12-19"),
  touching `school/SEAL_2026-12-19-lesson10-confirmation.md`
  and `school/lab10_day3.py`.
- Script hash verified before running:
  `sha256(school/lab10_day3.py) =
  ed5bd8615094c32ce52c2ded0d5b8c474fb8f7c774d535d296e07d9c06fc0ca9`,
  matching the sealed value exactly.
- The script, the seal, `check_loop.py`, and `lab10_day2.py`
  were not edited before or during the run. The script was
  run exactly once; this first run is the confirmation
  reading.

## Confirmation run output (verbatim)

```
PASS B1 check_loop re-run pass=29 fail=0 exit=0
PASS B2 break strictly increasing, margin >= 1/2 b(0.1)=0.1388 b(0.5)=0.5489 b(0.9)=0.9065 margin=0.7677
PASS B2 soothe plant refuses ignition at both hostile arms soothe b(0.5)=0.2289 b(0.9)=0.2665 both < 0.6; break b(0.9)=0.9065 >= 0.6; soothe move=0.1277 < margin/2=0.3838
FAIL B2b partial restoration priced as partial soothe=0.2665 < partial(c=1/2)=0.9194 < break=0.9065
PASS B3 mapping 8/8 + resistor + public-cut break steps=8/8 resistor=context-drop (step 4), carried by filter (step 1)
PASS B3 plant blank-step8 refuses 
PASS B3 plant soothing break refuses 
PASS B3 plant builder-cut break refuses 
PASS B4 one-sided leaves other ignited breaker a=0.2269 other b=0.8634
PASS B4 two-sided ends both low a=0.2057 b=0.2057
PASS B5 cycles=0 refuses, no reading reading=None refusal=THETA-empty-run
PASS B6 day-2 script still passes its bars exit=0
LESSON10 CONFIRMATION: FAIL ['B2b partial restoration priced as partial']
```

Exit code 1. Twelve bars read; eleven pass, one misses.

## Bar readings

- B1 instrument re-run: PASS. `check_loop.py` read 29 pass,
  0 fail, exit 0. The instrument itself did not regress.
- B2 break arm: PASS under the lab10_day3.py run. The true
  break reads strictly increasing across the boundary:
  0.1388 at h=0.1, 0.5489 at h=0.5, 0.9065 at h=0.9; margin
  0.7677, over the 1/2 bar in seal commit f625b0e.
- B2 soothe arm: PASS under the lab10_day3.py run. The
  soothe plant refuses ignition at
  both hostile arms (0.2289 at h=0.5, 0.2665 at h=0.9, both
  under 3/5) while the break ignites at h=0.9 (0.9065);
  soothe movement 0.1277 stays under half the break margin
  (0.3838). The day-2 restated form holds on the harder cut.
- B2b partial restoration: FAIL. The reading required by
  seal commit f625b0e was soothe (0.2665) < partial at
  c=1/2 < break (0.9065) at h=0.9. The partial plant read
  0.9194 — beyond the break pole, not between the poles.
  This is the falsifier named in seal commit f625b0e
  firing: the partial plant reads at or beyond a pole.
- B3 mapping: PASS under the lab10_day3.py run. The fresh
  podcasts-page case mapped 8/8
  steps with case content; resistor named as context-drop
  (step 4) carried by filter (step 1); the break reads the
  public cut at delivery time. All three plants refuse:
  blank step 8, the soothing break, and the builder-cut
  break ("re-check the build log").
- B4 two-sided control: PASS. One-sided break leaves the
  other side ignited (breaker 0.2269, other 0.8634);
  two-sided break ends both low (0.2057, 0.2057).
- B5 refusal is not a reading: PASS. `run(cycles=0)` returned
  no reading (`reading=None`, `refusal=THETA-empty-run`) and
  was treated as a refusal throughout.
- B6 no regression: PASS. The day-2 script still passes its
  own bars unchanged (exit 0), read from this run.

## The miss, with its case

B2b's sealed form priced partial restoration on the raw
reading ordering at a single h: soothe < partial < break.
The instrument does not order restoration that way. A
post-run diagnostic trace of the Loop Meter (not a re-run of
the confirmation script; used only to name the case) shows
why. Step R2 gap-fill adds a non-negative boost
`g*u*(1-r)` before context restoration, so at h=0.9 the
pre-context reading hits 1.0000 on the positive-delta
latches. Step R4 context restoration pulls the reading
toward h with weight `0.8*c`: the full break pulls 1.0000
down to 0.9200, the partial plant only to 0.9600. Stronger
restoration vents more of the gap-fill overshoot above h,
so the raw reading falls as c rises. The diagnostic c-sweep
at h=0.9 reads c=0: 0.9323, c=1/4: 0.9258, c=1/2: 0.9194,
c=3/4: 0.9129, c=1: 0.9065 — strictly decreasing in c. The
"break" is the lowest raw reading among the target=h arms,
not the top pole; B2b named its poles on the value cut
while restoration is priced on the accuracy cut. Two cuts
billed as one: CUT-SLIP in the bar's design, caught by the
plant doing exactly its job.

On the accuracy cut the partial plant is priced partial, as
intended. Distance to h at h=0.9: break 0.0065, partial
0.0194, soothe 0.6335 — strictly between. Discrimination
margin across the boundary: soothe move 0.1277, partial
0.7030 (0.9194 − 0.2164 at h=0.1), break 0.7677 — strictly
between. The c-sweep margins are monotone in c (c=0: 0.6383,
c=1/2: 0.7030, c=1: 0.7677). None of this passes today's
run: the seal fixed B2b in its raw-ordering form, bars do
not move after the run, and the FAIL stands.

Restatement, for the next seal only: B2b in θ-native form —
partial restoration is priced partial on discrimination,
requiring soothe move < partial margin < break margin and
|partial(0.9) − 0.9| strictly between |break(0.9) − 0.9| and
|soothe(0.9) − 0.9|, with the c-sweep margin monotonicity as
the plant guard. Falsifier: the partial margin reads at or
beyond either pole, or the distance ordering flips.

## Verdict and closing condition

PARTIAL CLOSURE stands. What is clean: the instrument, the
three-arm discrimination in its restated ignition form, the
fresh-case mapping with its public-cut break and all three
plants, the two-sided control, refusal handling, and no
day-2 regression. What is not: B2b as sealed.

Next closing condition, named from the miss: a new
confirmation day, sealed before it runs, with B2b in the
θ-native margin/distance form above and a fresh live case,
first-run clean on all bars. James may also rule, under the
S4 precedent, that the restated-with-case bar counts clean;
without that ruling the re-sealed day is the closing route.
Real-loop generality stays OPEN either way.

Journal: one entry appended (L10DAY3); `journal.py check`
reads PASS, 98 entries, 0 OPEN (CUT-SLIP 17, still a
recurring generator). This report read PASS under the
pocket check script (sentence guard 53 sentences, 20 risk,
0 flags after six R-SEAL restatements naming seal commit
f625b0e and the lab10_day3.py run; word-cost PASS). The pre-existing journal sync to the
lab-baxter copy remains owed and now carries the COUNCIL and
L10DAY3 entries.

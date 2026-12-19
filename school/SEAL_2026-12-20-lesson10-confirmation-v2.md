# Seal — Lesson 10 confirmation v2, 2026-12-20

Written and committed on the evening of 2026-12-19, before the
confirmation script is run. The run happens on 2026-12-20; that
first run is the confirmation reading. Bars do not move after
the run; a miss is restated with its case or kept as a FAIL in
the record, and Lesson 10 stays at PARTIAL CLOSURE. The day-1,
day-2, and day-3 checkers are not edited; the day-3 script's
sealed hash is itself a bar (B6).

Why this seal exists: the 2026-12-19 confirmation missed one
sealed bar, B2b, on its first run. The miss carried its case:
B2b named its poles on the value cut while restoration prices
on the accuracy cut, so the partial plant read 0.9194 beyond
the break pole 0.9065 at h=0.9. The report named the closing
condition: a new confirmation day, sealed before it runs,
with B2b in theta-native margin/distance form and a fresh
live case, first-run clean. This seal is that day. James may
still rule under the S4 precedent that the restated-with-case
bar counts clean; absent that ruling, this run decides.

Script: school/lab10_day4.py, written and compile-checked on
2026-12-19, deliberately not run.
sha256 = b0f0825e0dd2904e561a15c6bd8c1c023f2f89941e95dcd49113dbf3e2db0627

V: readings in [0,1] from the Loop Meter model cut (exact
rationals, grid 10000), plus one fresh live case mapped onto
the eight poster steps.
G: the eight poster operators as implemented in
fallacies/loop_meter/loop_meter.py; the mapping checker reads
step presence, named resistor, named break, and whether the
break reads the case's discriminating variable (the billing
domain fixed by claim and carrier, not the check's chosen
parameters).
θ: cycles=0 refuses (a refusal is not a reading); a break
whose reading does not move across the h boundary is refused
premise-unused; an incomplete mapping is refused, never
partially credited; any bar missed refuses the confirmation.

Fresh live case (not day 1's R-SEAL case, not day 2's
spectral-radius case, not day 3's podcasts-page case): the
2026-12-19 cancer-scan v2 finding on consistent histories.
The claim billed off-diagonals "exactly zero"; its check read
only the unstated U=identity surface cut. Admitting evolution
under a rational rotation U, the witness reads D=-144/625.
A scoped reading billed in unscoped language — the CL2 shape,
caught by the instrument CL2 helped build. Map all eight
steps; name the resistor that carried it; state the break one
latch earlier. The break must read the billing domain: what
the claim and carrier definitions quantify over, priced
before any HEALTHY billing.

Bars:
- B1 instrument re-run: check_loop.py passes all of its bars.
- B2 discrimination, three arms (unchanged from day 3): the
  true break reads strictly increasing across h = 0.1, 0.5,
  0.9 with margin at least 1/2 across the full boundary; the
  soothe plant (context aimed at a fixed soothing target 0.1)
  refuses ignition at both h = 0.5 and h = 0.9 (reads under
  3/5) while the true break ignites at h = 0.9; soothe
  movement across the full boundary stays under half the
  break's margin.
- B2b partial restoration, restated in margin/distance form
  (the day-3 miss's named restatement): at c = 1/2, the
  discrimination margin reads strictly between the soothe
  movement and the break margin, and the distance to h at
  h = 0.9 reads strictly between the break's distance and
  the soothe plant's distance. Partial restoration is priced
  partial on the accuracy cut, where restoration lives.
  Falsifier: the partial margin or distance reads at or
  beyond either pole.
- B2c c-sweep plant guard (new): discrimination margins at
  c = 0, 1/4, 1/2, 3/4, 1 read strictly increasing in c.
  The guard prices the ordering itself, so a single-arm
  coincidence cannot pass B2b. Falsifier: any adjacent pair
  fails to increase.
- B3 mapping: 8/8 steps present with case content, resistor
  named, break named and reading the billing domain. Plants
  refuse: a mapping with step 8 blank; a soothing break that
  does not read the billing domain; and a check-cut break
  ("re-run the check with its original parameters") that
  reads the wrong cut.
- B4 two-sided control: coupled one-sided break leaves the
  other side ignited (at least 3/5) while the breaker reads
  low (at most 3/10); two-sided break ends both low.
- B5 refusal is not a reading: run(cycles=0) returns no
  reading (THETA-empty-run), and the confirmation treats it
  as a refusal, never as a low reading.
- B6 no regression: the day-2 script still passes its own
  bars unchanged, and the day-3 script's sha256 still equals
  its sealed value ed5bd861... — the missed day's checker
  stands unedited in the record.

Falsifier: the soothe plant ignites at either hostile arm,
the partial margin or distance reads at a pole, the c-sweep
ordering flips, any mapping plant passes, check_loop.py
misses a bar, the day-2 script regresses, or the day-3 hash
differs.

Closing condition: all bars pass on the first run of
2026-12-20 → Lesson 10 CLOSED on the exercise cut (real-loop
generality stays OPEN, as sealed on day 2). Any miss →
PARTIAL CLOSURE stands, the miss kept in the record with its
case, and the next closing condition named from the miss.

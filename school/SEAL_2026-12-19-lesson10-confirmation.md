# Seal — Lesson 10 confirmation day, 2026-12-19

Written and committed on the evening of 2026-12-18, before the
confirmation script is run. The run happens on 2026-12-19; that
first run is the confirmation reading. Bars do not move after
the run; a miss is restated with its case or kept as a FAIL in
the record, and Lesson 10 stays at PARTIAL CLOSURE. The day-1
and day-2 checkers are not edited.

Why this seal exists: Lesson 10 closed day 2 (2026-12-18) at
PARTIAL CLOSURE because the first run missed one sealed
conjunct (the soothe plant's absolute movement, restated with
its case to the ignition flip). The named closing condition is
a first-run-clean confirmation day. Sealing tonight, on a
fresh case and a harder cut, is what makes tomorrow's run a
confirmation rather than a rehearsal. If it runs clean first
time, Lesson 10 closes without needing a ruling on whether
restated-with-case counts clean.

V: readings in [0,1] from the Loop Meter model cut (exact
rationals, grid 10000), plus one fresh live case mapped onto
the eight poster steps.
G: the eight poster operators as implemented in
fallacies/loop_meter/loop_meter.py; the mapping checker reads
step presence, named resistor, named break, and whether the
break reads the case's discriminating variable (the public
cut, not the builder cut).
θ: cycles=0 refuses (a refusal is not a reading); a break
whose reading does not move across the h boundary is refused
premise-unused; an incomplete mapping is refused, never
partially credited; any bar missed refuses the confirmation.

Fresh live case (not day 1's R-SEAL case, not day 2's
spectral-radius case): the 2026-12-18 podcasts-page refresh.
The refresh verified 22 episodes current on the builder cut
and reported the page refreshed, while the public link still
served the previous build until re-shared — a builder-cut
reading at risk of being billed as the public reading
(OUTPUT-AS-WORLD / CUT-SLIP, the journal's two leading
generators). Map all eight steps; name the resistor that
carried it; state the break one latch earlier. The break must
read the public cut: what the shared link serves, and the
re-share state, at delivery time.

Bars:
- B1 instrument re-run: check_loop.py passes all of its bars.
- B2 discrimination, harder cut (three arms): the true break
  reads strictly increasing across h = 0.1, 0.5, 0.9 with
  margin at least 1/2 across the full boundary; the soothe
  plant (context aimed at a fixed soothing target 0.1) refuses
  ignition at both h = 0.5 and h = 0.9 (reads under 3/5) while
  the true break ignites at h = 0.9; soothe movement across
  the full boundary stays under half the break's margin. The
  soothe conjunct is sealed in its restated, θ-native form
  from day 2 (ignition flip), not the falsified absolute-move
  form.
- B2b partial-restoration plant (new): context restored at
  half weight (c = 1/2, target = h) reads strictly between
  the soothe plant and the true break at h = 0.9. Partial
  restoration is priced as partial, not rounded to either
  pole. Falsifier: the partial plant reads at or beyond
  either pole.
- B3 mapping: 8/8 steps present with case content, resistor
  named, break named and reading the public cut. Plants
  refuse: a mapping with step 8 blank; a soothing break that
  does not read the public cut; and a builder-cut break
  ("re-check the build log") that reads the wrong cut.
- B4 two-sided control: coupled one-sided break leaves the
  other side ignited (at least 3/5) while the breaker reads
  low (at most 3/10); two-sided break ends both low.
- B5 refusal is not a reading: run(cycles=0) returns no
  reading (THETA-empty-run), and the confirmation treats it
  as a refusal, never as a low reading.
- B6 no regression: the day-2 script still passes its own
  bars unchanged, read from the confirmation run.

Falsifier: the soothe plant ignites at either hostile arm,
the partial plant reads at a pole, any mapping plant passes,
check_loop.py misses a bar, or the day-2 script regresses.

Closing condition: all bars pass on the first run of
2026-12-19 → Lesson 10 CLOSED on the exercise cut (real-loop
generality stays OPEN, as sealed on day 2). Any miss →
PARTIAL CLOSURE stands, the miss kept in the record with its
case, and the next closing condition named from the miss.

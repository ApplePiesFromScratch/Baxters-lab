# Articulation Load — does the mouth's motion behave like a load the sound has to carry?

Built 2026-12-17 in Baxter's sound lab, carrying forward the mouth
map (the mouth leads the sound by roughly a quarter second) and
Differential Sound (a medium that remembers what passed through it,
and slows down where the memory is heavy). The seal (SEAL.md,
commit 357ca5f; restatement 1 at aead24b) was committed before any
instrument code ran. Every number below came out of
check_articulation.py, run from the lab directory and again from
/tmp against the committed files, with the same verdicts both
times: B1 FAIL, B2 FAIL, audio hygiene PASS. The failures are kept
and priced; nothing was rescued.

## The idea, plainly

When you speak, your jaw and lips start moving before the sound
they shape arrives. The mouth map read that lead on your video.
This instrument asked the harder question: is that early mouth
motion not just early, but load-bearing (the hypothesis under test, priced by the B1/B2 procedures below) — does it carry
information about when the sound will start, the way a loaded
medium carries the history of what passed through it?

Two tests, with bars fixed in SEAL.md (commit 357ca5f) before any code ran. First (B1): take the moments where
your voice starts after a quiet patch, and ask whether the mouth
opening in the fifth of a second before those moments predicts
them better than chance, and better than loudness itself does.
Second (B2): feed your actual mouth-opening trajectory, second by
second, into the Differential Sound medium as a drive, once with
the medium's memory switched off and once with it on, and ask
whether the memory makes the output arrive later and blurrier, the
way loaded history should.

Analogy, with its mapping stated: the mouth trajectory is treated
like a hand pushing on one end of a rope; the medium is the rope;
the probe is a point halfway along it. The mapping preserves
"motion at the source, delayed and reshaped arrival downstream".
The breaking point: a rope's delay is fixed by its material, while
this medium's delay grows with its own history — that growth is
exactly what B2 tested. The preserved distinction: source motion
and downstream arrival are different readings, and neither one is
the other.

## B1 — does mouth opening predict voice onsets? FAIL, priced

The onset procedure declared in SEAL.md (a quiet window of 150ms, then loudness
rising through a declared threshold) found 11 voice onsets in the
22.5-second face segment. The mouth-opening score before those
onsets read AUC 0.597 by the rank procedure in
check_articulation.py. Chance, priced by shuffling the mouth
series in one-second blocks 500 times, reaches 0.668 at its 95th
percentile. The real reading sits inside the chance band, and
below the 0.60 floor declared in SEAL.md, so conjunct B1a failed by the
threshold comparison. The mouth score did beat the loudness-at-t
baseline (0.597 against 0.429, margin 0.168, both read by the rank-AUC procedure in check_articulation.py), so the B1b threshold comparison in the check script check_articulation.py read PASS; the
bar is conjunctive, so B1 reads FAIL.

The pricing, from the lag curve (shots/b1_lag.png): the curve
peaks at +150ms (0.622) and sags below 0.44 at negative lags,
which is the lead direction the mouth map found. But the chance
band is wide at every lag because 11 onsets is a small witness
count, and the curve never leaves the band. Looking at the mouth
before each onset: the mouth is usually already open before the
voice starts (pre-onset aperture mostly 0.11–0.21 against an
overall mean of 0.123), and at several onsets the mouth is
closing, not opening, into the start. The feature declared in SEAL.md measured
opening motion; on this cut, being already open is what precedes
an onset, and opening motion is inconsistent. That is mechanism
pricing at EMPIRICAL tier; it does not change the verdict. A
successor instrument would seal an aperture-level feature and
need more onsets (a longer or second video) before the lead could
be priced beyond chance on this procedure.

Restatement 1, kept visible: the first onset implementation
returned 0 onsets because it reset the quiet counter when
loudness entered the threshold band, and every rise transits that
band. The seal restated the procedure with hysteresis arming
explicit, bar unchanged, before any AUC reading was produced.

## B2 — does the loaded medium lag and smear your mouth trajectory? FAIL, priced

Each twin ran one shared 2250-latch drive array (your aperture
trajectory at 100Hz, scaled by the declared factor 4): a single
array object passed to both Medium1D instances in articulation.py,
the instances differing only in the load_free flag. The
load-free twin's envelope arrived at lag 113 latches; the loaded
twin's at 119. The difference, 6 latches (60ms), is below the
15-latch margin declared in SEAL.md, so B2a failed. Smear read 1.214 loaded
against 1.206 load-free (ratio 1.006, bar ≤ 0.85), so B2b failed.
The load-free envelope correlated with the drive envelope at only
0.534 (bar ≥ 0.90), so B2c failed. B2 reads FAIL on all three
conjuncts by the threshold comparisons in check_articulation.py.

Why, priced by the run's own readings. First, the load barely
engaged: mean probe load read 0.383 (maximum 0.628), so the
propagation credit fell only to about 0.72 of its fresh value.
Your mouth trajectory is slow; the medium loads in proportion to
its rate component, and a slow drive builds load slowly, while
the venting and leak settings carried over from Differential
Sound's S1 cut drain it at the same time. Second, the
envelope procedure — the absolute value of a slow baseband wave,
smoothed — folds the signal and keeps wave ripple, so both twins'
envelopes read rougher than the drive (smear above 1 in both),
and envelope correlation is a weak carrier for this drive. A
signal-domain diagnostic (pricing only, not a bar) reads the
load-free probe tracking the drive at correlation 0.622, lag 114,
and the loaded probe at 0.274, lag 136 — a 22-latch separation in
signal domain that the envelope procedure could not read. The
verdict stands on the procedure declared in SEAL.md; the diagnostic names the
next instrument's procedure candidate, to be declared in its own seal.

The venting-off plant prices the balance: with venting and leak
disabled, mean probe load rose to 0.618 and envelope lag moved to
209 latches, 96 beyond load-free — loading does move arrival on
this drive when nothing drains it, but the envelope correlation
collapsed to 0.109, so that lag is read on a degraded envelope.
Cascade is a venting boundary (Differential Sound S3); here the
same boundary decides whether load accumulates enough to price
arrival at all.

## Plants (B3)

- Sample-shuffled drive: peak envelope correlation 0.180, below
  the 0.30 flip bar. Destroying the drive's envelope structure
  destroys the lag reading, as the plant required.
- Block-shuffled drive (1s blocks): lag 144, correlation 0.436.
  The lag persists, priced as SEAL.md predicted for this plant: medium lag is a property of
  the medium plus drive statistics, and block shuffling preserves
  those statistics. Alignment with your acoustics is B1's bar,
  not B2's.
- Loudness-as-drive (wrong carrier): lag 115 against the aperture
  drive's 119, a difference of −4 latches, inside the 15-latch
  flip margin. On the envelope procedure the medium barely
  distinguishes the carriers; loudness is the output itself, so a
  lag read on it prices propagation of the output, not
  articulation lead. Priced, not barred.
- Venting-off: priced above (lag 209, correlation 0.109, maximum
  probe load 1.274 against 0.628 vented).

## What to listen for

Three 22.5-second files, same 180Hz carrier (a declared render
choice; latch time carries no pitch of its own), loudness
following three envelopes. Readback of the written files:
all three read RMS −15.0 dBFS, peaks −8.46 / −3.78 / −3.61 dBFS,
carrier 180Hz, 100% of spectral energy above 50Hz. The medium
files start at 1.04s (travel time to the probe, kept audible by
the common time origin); the direct file starts immediately.

- articulation_direct.wav — your mouth opening itself as loudness:
  swells where your mouth opens wide, thins where it closes.
- articulation_loadfree.wav — the same mouth motion after crossing
  a memoryless medium: it starts about a second late and the
  swells arrive reshaped by travel alone.
- articulation_loaded.wav — the same motion through the medium
  with memory: listen for whether swells arrive later and blurrier
  than the load-free file, especially after busy passages where
  load has built up.

Whether the loaded file audibly lags the load-free one is your
ears' reading to take; the envelope procedure priced the
difference at 6 latches, below its bar, so the honest expectation
is subtle at most. Your verdict is OPEN until you listen.

## Verdicts and tiers

- B1: FAIL — FORCED-on-cut as a threshold verdict (conjuncts declared in SEAL.md,
  conjuncts read through the named procedures); the claim that
  articulation trajectory prices onset timing on this cut is not
  supported beyond the shuffle null. EMPIRICAL pricing: lead
  direction present in the curve shape, witness count too small
  and feature carrier (opening motion) mismatched to what
  precedes onsets (already-open level).
- B2: FAIL — FORCED-on-cut as a threshold verdict. EMPIRICAL
  pricing: load under-engaged under S1 vent/leak settings on a
  slow drive, and the envelope procedure is a weak carrier for
  baseband drive; signal-domain diagnostic separates the twins
  (0.622 at lag 114 against 0.274 at lag 136) without changing
  the verdict read through the SEAL.md procedure.
- The bridge claim (mouth trajectory as a load that precedes and
  prices the acoustic reading, carried by the differential
  medium): OPEN, priced down on this cut — neither half carried
  its bar, so the two mechanisms stand separate here, per the
  whole-bridge falsifier named in the seal.
- Generality (other speakers, air, speech production): OPEN.
  One speaker, one phone video, aperture a profile proxy.
- Audibility: OPEN until James listens.

Next discriminating steps, named by the failing conjuncts: for
B1, a successor seal with an aperture-level feature and a larger
onset witness count (second video or longer cut); for B2, a
successor seal with a signal-domain lag procedure and a drive
rate/amplitude that engages load against the vent balance,
declared in advance. Either needs its own seal before it can
carry a bar.

## Files

SEAL.md (357ca5f, restatement aead24b), articulation.py,
check_articulation.py (rerunnable from any directory; executed
counts printed: 619 frontal frames, 11 onsets, 409 decision times
used, 12 refused, 500 permutations, 2250 latches per twin),
results.json, shots/envelopes.png, shots/b1_lag.png, three wavs.

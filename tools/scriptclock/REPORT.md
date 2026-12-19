# ScriptClock — a real bottleneck, widened

James's charge (2026-12-17): find a real problem, solve it with the
tools, test it, make it usable by others. The bottleneck: TTS podcast
scripts overshoot their duration target because the naive
words-per-minute estimate misprices spoken time. Each overshoot costs a
full render cycle plus unpublish/republish churn. The resistor is the
estimator.

## The cut

V: 17 script/audio pairs (every published episode across 8 shows,
2026-12-14..17). G: least squares over per-speaker characters, turns,
sentences — exact Fraction arithmetic. θ: bars sealed before fitting
(SEAL.md, commit 33c7c4a); a script with no parseable turns gets a
refusal, never a reading.

## What the data said

Words are the wrong carrier. Word-based models (per-speaker words,
turns, sentences, number-words) all did *worse* than the naive baseline
in leave-one-out — median error 4.5–4.8% against naive 3.45% — because
word count throws away word length, which is where the time lives.
Characters carry the time: synthesis pays per character spoken.

Final model: seconds = 0.06684·Baxter_chars + 0.07105·Theta_chars +
0.88183·turns + 0.12756·sentences. In plain terms: Baxter speaks about
15.0 chars/sec, Theta about 14.1, each speaker turn costs about 0.88s,
each sentence about 0.13s.

## Bars (declared in SEAL.md at commit 33c7c4a before any fit ran; verified by check_scriptclock.py)

- B1 PASS: leave-one-out median error 1.013% vs naive 3.454% — a 70.7%
  relative improvement (bar: ≥30%).
- B2 PASS: 17/17 predictions within ±10% (bar: ≥90%); worst case 2.37%.
- B3a plant PASS: shuffled durations destroy the fit (29.36% median
  error) — the model reads structure, not noise.
- B3b plant PASS: dropping the turn-cost term degrades median error
  1.013% → 1.463% (delta +0.450, priced) — the term earns its keep.

## The worked example

Ledger Ep2: the helper's script-check estimated 15.1 min; the render
came out at 1202.5s (20.0 min) and shipped over-length. ScriptClock,
run on that script today, predicts 1204s (20.1 min, interval
19.5–20.7) and returns THETA against the 15-min band with a concrete
cut: about 713 words, longest turns named. One pre-render check would
have replaced a publish-and-apologise cycle with a five-minute trim.
Special AI Report Ep2's two unpublished renders (1313s, 958s) are the
same failure at higher cost: two full synthesis cycles spent learning
what one arithmetic pass now states up front.

## How the flow widens

At the current cadence (7 daily shows + 1 weekly), the observed
overshoot rate was 2 of the last 17 episodes needing re-render or
shipping over band — roughly one wasted render cycle per week, plus
manual script-shortening guesswork on others. ScriptClock converts
that into a sub-second pre-check: predicted duration with interval,
PASS/THETA verdict, and named trim candidates. The bottleneck moves
from "render, discover, unpublish, guess, re-render" to "price, trim,
render once."

## Honest limits

- Calibrated on two voices (Baxter/Theta) and one TTS engine; other
  voices need recalibration (README shows how; the fit procedure is
  the portable part).
- Numbers-in-words did not earn a term: expanded numerals are already
  counted as characters, and adding the term did not improve LOO.
- Interval is ±3%, set from the LOO worst case (2.37%), not from hope.
- Generality beyond this cut is OPEN until someone recalibrates on
  another voice pair and the character-carrier claim survives.

Tiers: B1/B2/B3 verdicts FORCED-on-cut (arithmetic on the dataset
frozen in dataset.json at the seal commit 33c7c4a); the character-carrier mechanism EMPIRICAL on this cut;
generality OPEN.

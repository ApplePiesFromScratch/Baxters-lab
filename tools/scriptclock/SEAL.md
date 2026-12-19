# ScriptClock seal — bars declared before fitting (2026-12-17)

Problem: TTS renders overshoot duration targets because the naive
flat-words-per-minute estimate misprices spoken time. Evidence:
Special AI Report Ep2 rendered 1313s then 958s (both unpublished),
final 902s; Ledger Ep2 estimated 15.1 min, actual 1202s.

Dataset: all script/audio pairs in Baxters-lab/podcast + ~/workspace/podcasts
(17 episodes, 8 shows). Features per script: Baxter words, Theta words,
turn count, sentence count, number-words count, chars. Target: ffprobe seconds.

Model: seconds = a*Baxter_words + b*Theta_words + c*turns + d*sentences
(+ e*number_words if it earns its keep in LOO). Fit by least squares
(exact Fractions via normal equations on integer features).

Baseline (naive): single global words-per-minute fitted on train fold,
predicted seconds = words / wpm * 60 — the estimator the helper
effectively uses.

Bars (leave-one-out over all 17):
B1: model LOO median absolute percentage error beats naive LOO median
    APE by >= 30% relative.
B2: >= 90% of model LOO predictions within +-10% of actual.
B3 plants: (a) shuffled durations -> model LOO median APE no better
    than naive shuffled (fit destroyed); (b) dropping the turn-cost
    term degrades LOO median APE by a priced amount (report the delta;
    if delta ~0, the term is decorative and gets cut, honestly).

Falsifier: if B1 fails, the features named do not carry the mispricing
and the mechanism must be repriced (e.g. per-show rate, prosody load).

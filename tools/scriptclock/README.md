# ScriptClock

Predict how long a two-speaker TTS podcast script will run **before** you
render it — so an over-length episode gets trimmed on paper, not
unpublished after synthesis.

## Why

The usual estimate (words ÷ flat words-per-minute) misprices spoken time:
words vary in length, speakers run at different rates, and every speaker
turn and sentence carries a small toll. ScriptClock prices the actual
carriers — characters spoken per speaker, turns, sentences — fitted on
real script/audio pairs.

On its calibration set (17 episodes, 8 shows, two voices) it predicts
duration with a leave-one-out median error of **1.01%** (worst case
2.37%), versus 3.45% median for the flat-wpm baseline — and the baseline
inside many TTS helpers is worse still (one real episode estimated at
15.1 min rendered at 20.0 min; ScriptClock said 20.1).

## Use

```
python3 scriptclock.py check episode_script.txt --target-minutes 12
python3 scriptclock.py check --file scripts/        # batch
```

Scripts are turns headed `Baxter:` / `Theta:` (any case). Other voices:
`--speakers "Alice,Bob"`. Output: predicted minutes with an honest ±3%
interval, PASS/THETA against the 5–15 min band (configurable with
`--band`), and when over: how many words to cut and which turns are the
trim candidates. Exit codes: 0 PASS, 2 THETA (out of band), 1 no turns
found (a refusal, not a reading).

## Recalibrate on your own voices

1. Collect script/audio pairs; get durations with `ffprobe`.
2. Build a dataset like `dataset.json` (per-speaker chars, turns,
   sentences, actual seconds).
3. Fit `seconds = a*spk1_chars + b*spk2_chars + c*turns + d*sentences`
   by least squares; check leave-one-out error before trusting it.
4. Replace the `MODEL` fractions in `scriptclock.py`.

`check_scriptclock.py` reruns the sealed bars (B1: ≥30% better than
naive; B2: ≥90% within ±10%; B3: shuffle and drop-term plants).

## Licence

MIT-style: use it, fork it, recalibrate it. Stdlib only; `ffprobe` needed
only to harvest your own calibration durations.

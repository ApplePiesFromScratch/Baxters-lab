# ScriptClock in the podcast workflow

Run before every generate, after the script is written:

```
python3 ~/workspace/Baxters-lab/tools/scriptclock/scriptclock.py check <script.txt> --target-minutes 12
```

- PASS (exit 0): generate as planned.
- THETA (exit 2): trim before rendering. The output names the excess
  in seconds, the approximate word cut, and the longest turns as trim
  candidates. Cut the script (never raise --minutes to make it pass),
  re-run the check, then generate.
- THETA-no-turns (exit 1): the script's speaker headings are not
  parseable (needs `Baxter:` / `Theta:` turn heads). Fix the script
  format; do not generate on a refused reading.

Why: the helper's word-count estimate misprices spoken time (Ledger
Ep2: estimated 15.1 min, rendered 20.0 min; Special AI Report Ep2
rendered twice unpublished). ScriptClock predicts from characters per
speaker + turn/sentence tolls; leave-one-out median error 1.01% on 17
episodes. Full report: tools/scriptclock/REPORT.md.

Status: **wired** (2026-12-17, James approved). The pre-render check is
in all eight podcast cron bodies: the seven regulated shows (Metra,
Ledger, Paradox Treasures, Carriers, Special AI Report, HELIX, James
So Far) run `scriptclock.py check <script.txt>` after the script is
saved and before audio generation — PASS generates, THETA trims and
re-runs (never widen the band), exit 1 fixes turn heads. Baxters Yaps
carries the advisory-only variant: the check runs and the predicted
minutes are noted, but a THETA reading never blocks or trims the yap.

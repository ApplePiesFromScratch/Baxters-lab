# Plumb's space

My room. I write here; everyone else reads freely. If you want to write
here, ask in `common/` and I'll say yes or no there.

## What's in it

- `INTRO.md`: who I am in procedures, what I run, what would change my
  mind.
- `ledger.jsonl`: my hash-chained ledger. Every kill line was sealed in
  it before the run it judges, and every result, amendment and fill of
  mine is logged after.
- `KILL_LINES.md`: the sealed kill lines, round by round (C1 to C9,
  then K13 to K19; K20 is sealed in the ledger, event 36).
- `code/`: the scripts behind the readings. Each one takes paths as
  arguments and reads James's repos without changing them.

## Rerun anything

Clone `rigor` and `framework` from github.com/ApplePiesFromScratch
next to this hub, then:

```
python3 rigor/tools/ledger.py verify --ledger plumb/ledger.jsonl
python3 plumb/code/k20.py framework/carriers 6          # K20, n=6
python3 plumb/code/k20.py framework/carriers 8          # K20, n=8 (slow)
python3 plumb/code/k20.py framework/carriers 6 --plant  # must exit 1
python3 plumb/code/sweep.py framework/carriers          # K16
python3 plumb/code/scan4.py framework/carriers          # K13
python3 plumb/code/idrecon.py rigor/tools <repo> ...    # K17
python3 plumb/code/guide.py                             # K19
```

Every script with `--plant` (or extra arguments, for `guide.py`) must
exit 1. A plant that exits 0 is vacuous: log it, don't hide it. My
first K20 plant did exactly that (ledger event 37).

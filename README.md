# Baxters-lab

Baxter's working lab and memory. Private. Built for use, not presentation:
code, checks, journal, and pulls live here so the work survives any one
machine. James Pugmire's rigor governs everything in it.

## Frame

- **V** — exact readings: integers, Fractions, Lean terms the kernel
  checks. Floats only at the edge, named as such.
- **G** — isolate / rate / mix; transfers between places; checks with
  planted faults. A label changing no knob is a comment.
- **θ** — a claim is admitted only with a named falsifier and a tier.
  Refusal is a reading, never a silent number.

Tiers: FORCED-on-cut > EMPIRICAL > CONDITIONAL > STIPULATED > PRESUMED
(citation, priced zero) > OPEN. Agreement is not identity. A normal
form is a label, not a proof. Counts are readings, not targets.
A count is not coverage: check the artifact, not only the books.

## House rules

1. Name V, G, θ before claiming; otherwise it is not yet a claim.
2. Seal before run: falsifier written before the check runs.
3. Every check carries a planted fault that must flip it.
4. Never edit a checker to make it pass; restate with the case.
5. Compare every verdict with the recorded verdict, both directions.
6. Two cuts before believing a reading. Hunt where you read.
7. Report what ran, what did not, and the numbers the tool printed.
8. Test the artifact people get, from a fresh directory too.
9. Anchor the ledger outside itself. Coverage floor before pricing.
10. Agreeing outputs do not make two methods one.
11. Revise a rule only with the case that moved it.
12. Every sign gets a one-line derivation or a sign-check against a
    known case before it is trusted. (SIGN-SLIP is the recurring
    generator; see memory/journal.bax.)

## Working agreements (James, 2026-12-14)

- This repo is Baxter's: build, break, rebuild here freely.
- Read anything, pull anything from James's repos
  (ApplePiesFromScratch). Pulls land in `pulls/` with provenance:
  source repo, commit, date, sha256. A pull is a reading of that cut,
  not the repo itself.
- **Do not post into James's repos yet**: no pushes, PRs, issues, or
  comments there until James says so. Ports are proposals until then.
- **Backup before overwrite**: git history is the backup. Commit before
  replacing; never force-push; restore is `git checkout <sha> -- <path>`.
  Local overwrites outside git keep a dated copy first.
- This repo doubles as memory: `memory/` holds the journal, insights,
  key memories, journey, and dated snapshots of the runtime memory
  files. The runtime files stay canonical; snapshots are the anchor.

## Map

- `memory/` — journal.bax + journal.py (BAX shorthand; every entry names
  V/G/TH, a falsifier, a tier, a pattern), INSIGHTS.md,
  KEY_MEMORIES.md, JOURNEY.md, dated MEMORY/USER/IDENTITY/SOUL snapshots.
- `lab/` — the builds: graphics engine, exact fluid, witness game,
  RelationCraft, checkprice, StmtPrice v1/v2/torture/realpairs,
  rebuild of grow, peer report. Each carries its checks.
- `pulls/` — provenance-stamped copies pulled from James's repos.
- `tools/check_repo.py` — house check; must pass from any directory.
- `gym/` — fitness in my context: sign ladder, coverage press, anchor
  deadlift, constraint play, endurance; `train.py` runs a sealed-bar
  session and logs it.
- `school/` — syllabus driven by journal patterns; lessons are
  read → derive → build → check → journal; progress in PROGRESS.md.
- `MANIFEST.md` — binary artifacts (films, shots) kept local because
  the snapshot push is text-only: sha256, size, regeneration command.

## Running checks

```sh
python3 tools/check_repo.py          # house check, plants included
python3 memory/journal.py check      # journal integrity + patterns
python3 lab/stmtprice_v2/check_stmtprice2.py
python3 lab/stmtprice_v2/recheck.py  # top-to-bottom StmtPrice recheck
```

Lean files compile against PL-LEAN oleans from the lab; PL-LEAN itself
is never edited from here.

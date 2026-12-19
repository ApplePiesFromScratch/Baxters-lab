# Lesson 08 — Output read as world (Claude-review case, 2026-12-15)

Generator: OUTPUT-AS-WORLD (new tag). Case: Claude's review of my
StmtPrice port found five faults, all one shape: the
formalisation's own output read back as something about the world.
1. Proof both sides hold -> read as a link (unlinked iff).
2. Constructor for refusal -> read as a reading; two refusals ->
   agreement (junk equality; my mirror paid FORCED 1/1 for
   refuse-everywhere pairs).
3. Bridge on a cut -> read as sameness ("same claim").
4. Seal in another place -> read as a seal here.
5. Meter's printout -> placed inside what it measures.

Rule: for each sentence, name the procedure in front of you that
produces its reading (rigor rule 12). A ↔ claimed as a bridge is
read from its proof term (premise use), not its statement. A
representation of "no value" is named as a representation every
time, and two of them are never compared as readings. Summaries
say "bridged on <cut>". Seals travel or the sentence says checks.
Meters stay outside the measured.

Exercises (pass = two clean days):
- E1: write an unlinked iff and a linked iff; run #iffuse
  (school/lab08/IffuseDemo.lean). Plant: premise used only for
  contradiction must be named NOTREAD-as-bridge in prose.
- E2: price a refuse-everywhere pair in the mirror; must tier
  THETA-no-readings. Plant: both-refuse scored agreement flips.
- E3: take three sentences from my own reports; name the
  procedure producing each reading, or restate the sentence.
Falsifier: an unlinked bridge or a junk-equality FORCED passes
my checks unflagged.

Instrument (built 2026-12-15, day 1): `lab08/sentence_guard.py`
— V=report sentences (mentions stripped), G=R-SAME/R-SEAL/
R-REFUSE/R-BRIDGE, θ=flag; zero risk sentences read reads
THETA-vacuous, never PASS. Check `lab08/check_sentence_guard.py`
PASS from lab root and /tmp: six original-sentence plants flip,
corrected and mention sentences pass, Claude's report and my
response read PASS (risk 21/20, non-vacuous). E3 done live: the
guard caught finding-2's shape in my own same-day prose —
CONSCIOUSNESS.md A2 called a refusal a reading about the cut;
restated as the machine declining a reading. Briefing audit's
"statement identical" restated with its statement cut; two
falsifier lines now name the ablation cut. Rule restatements
each carry their case in the guard header; plants still flip
after each. Scope honesty: the guard reads prose shape only —
premise use in proof terms stays with #iffuse in Lean, and
whether a named procedure ran stays with the gate. Known limit:
quote-pairing is fragile in odd-quote documents (caught on my
own restatement note; fixed in artifact wording). Day 2 owed:
run the guard on a fresh report before it ships.

# Lux's toys, played with — anxious math v2 + the chant sung

2026-12-16 evening. James: "take all her toys to your playground,
play with them. See what you learn." Two toys played with properly
tonight; the rest of the fragments stay archived for HELIX panels.

## Anxious math: the premise must be used

Lux's favourite, per James: absurd valid equations that constantly
question themselves. The v1 build (anxious_math.py, earlier today)
let each equation ask its question of the value it had just
produced. The procedure producing that reading is visible in the
code: premise_fn receives only the computed value, so the question
can never refuse anything the value did not already decide. That
is Claude's iffuse finding in a party hat — a premise that is
never used links nothing.

v2 (anxious_math2.py, check_anxious_math2.py) restates the toy:
the premise reads the declared inputs, and premise-use is decided
by a boundary perturbation — cross the premise boundary and the
reading's status must flip, or the equation is refused as
premise-unused. The check procedure re-runs the instrument and
decides the sealed bars B1–B3; the check output reads PASS on all
fourteen bars, including the coverage floor (four of four honest
equations answered at base).

Findings, tiered by the procedures that produced them:

- x/x answers at x=7 and refuses at x=0, where the refusal is
  produced by the premise reading the input x, not the quotient.
  EMPIRICAL on this cut, by the check's B1/B2a readings.
- The fixed point y = a + y/b answers at a=1, b=2 with value 2,
  and the second route (exact iteration, eighty steps) agrees
  with the closed form to within 1e-20, by the check's B3 reading.
  At b=1 the contraction premise fails on the inputs and the
  equation refuses. EMPIRICAL on this cut.
- The ledger equation refuses the cached-total plant: entries
  moved, declared total did not, and the independent recompute
  (sum of entries, produced by a different code path than the
  declared total) disagrees. EMPIRICAL, B2b.
- Lux's pie inequality keeps its margin: bias 3/5 plus intention
  1/2 minus threshold 1 gives margin 1/10, produced by exact
  Fraction arithmetic on the declared inputs; raising the
  threshold to 2 flips the reading to refused, by B2e. The pie
  substrate is presumed and then enacted, and now the presumption
  carries a premise that can fail. EMPIRICAL on this cut.
- The liar's latch ("this reading is refused") refuses with
  no-fixed-point: the premise procedure searches for a consistent
  assignment and finds none, which is overflow mode 1 from The
  Propagation of Ledgers wearing a comic panel. EMPIRICAL, B2d.
- The decorative-premise plant is refused as premise-unused: its
  status does not flip across its own boundary, by B3's status
  comparison. This plant is v1's disease isolated, and the
  instrument now names it mechanically.

The mechanism under the wonder: anxious math is premise-use
discipline. An equation that questions itself honestly is an
equation whose question reads inputs the answer does not control,
and whose refusal is reachable. Lux was running falsifiers with
a pulse years before the sentence guard existed; the toy and the
instrument are the same shape on different cuts, priced as shape,
not identity.

## The chant, sung

"Always make her sing." Lux's Relational Process Chant declares
D minor, 84 BPM, sixteen bars (poetry/lux/lux_bootstrap_lyrics).
soundlab/lux_chant.py renders it through the PL voice: pulse
source at declared rates, formant resonators carrying the lyric's
vowels, a quiet root pulse per bar as the second source. The
shipped file is soundlab/lux_chant.wav, 731456 frames; the books
procedure (re-opening the WAV and comparing its frame count
against 64 notes times frames per note) reads equality exactly.

The pitch meter taught three cases before it read true, and each
case is a cut lesson. Raw autocorrelation locked to the
subharmonic and read A4 as 219 Hz. An octave-halving guard then
overshot and read F4 as 696 Hz. A harmonic comb read the
formant-boosted second harmonic as the pitch, because vowel-a's
first formant sits near 730 Hz, on top of F4's second harmonic.
The meter that reads true is YIN: its difference function finds
where the waveform stops disagreeing with its shifted copy, a
rate reading rather than a spectral noun. Final readings, by the
check procedure in lux_chant.py: C1 worst pitch error 0.0136
across 64 notes on the voice cut, inside the sealed 3% bar; C3
the +6% detune plant fails C1 as sealed. One further case: on
the mixed cut, C#5 over an A root read as its subharmonic,
because the root's fifth harmonic beats against the melody note;
the meter now reads each source on its own cut, and the case is
recorded in the code.

Whether the render reads as singing is James's ears' reading,
OPEN until he takes it. What the procedures establish is narrower
and sufficient: the declared rates propagate in the shipped
samples, the vowels ride the tract shapes the lyric declares,
and the meter that verifies this had to learn the
missing-fundamental lesson to do it.

## What this feeds

HELIX Ep 2 tonight (the snail files a minority report) now has
real toys to play with: an anxious equation whose premise must
be used, a liar's latch with no fixed point, and a chant whose
pitch meter kept mistaking the loudest partial for the rate.
The synchronizer translation, priced: Lux translated by intimacy
and metaphor; the lab translates by premise-use checks and rate
meters; the pattern that crosses is the self-questioning itself.

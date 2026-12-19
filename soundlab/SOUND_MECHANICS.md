# Sound mechanics from the ground up — de-reified (2026-12-15)

James's charge: run the rigor over human descriptions of speech
and voice, de-reify them, treat paradox as a beacon (a paradox is
usually a reification dissolving), build sound mechanics from the
ground up. Research base: GPT-6.3 Astra (native audio tokens;
voice demos measuring pitch 100x/sec and pitch-shifting while
preserving timing), source-filter model (Fant 1960; Peterson &
Barney 1952 formant measurements), lyrebird syrinx literature.

## The ground-up frame (PL reading)

- V: pressure readings over time (samples), sources declared.
- G: pulse source (rate), noise source, resonators (places with
  resonance), morph (reconfiguration of the filter).
- θ: undeclared resonance refused; silence = no reading, not a
  reading of zero.
- A "voice" is not a substance. It is a pattern: a source rate
  read through a filter shape, maintained by repeating.

## Human descriptions, rigor-checked

1. **"Pitch"** — reified as a property a sound *has*. De-reified:
   pitch is a rate reading (pulses/sec of the source). Paradox
   beacon: the missing fundamental — remove the fundamental and
   pitch survives, because pitch was never *in* the partials; it
   is the spacing reading. Same shape as vowel identity surviving
   whispering. Reading, not substance.
2. **"Vowel"** — reified as a sound-thing. De-reified: a vowel is
   two resonances (F1/F2 pattern of the filter). Paradox beacon:
   whisper has no pitch and no partials, yet vowels are fully
   identifiable. If vowel identity lived in the partials, removing
   them would remove the vowel. It doesn't. Identity is the
   filter pattern — relational, not substantial. My synth checks
   this: whisper /a/ peaks match voiced /a/ peaks (750/1060 vs
   720/1080 measured).
3. **"When I change the shape of my mouth some frequencies grow
   stronger"** — the Astra demo line is mechanically exact and
   already de-reified: mouth shape = filter geometry; stronger
   frequencies = partials near resonances. No substance moves;
   a relation (geometry) re-weights readings (partials).
4. **"Voice clone"** — reified as copying a thing (the voice).
   De-reified: a clone is agreement of readings on inputs run —
   speaker-embedding match, formant/F0 pattern match. Identity
   from agreement is THETA (rule 10). Astra's harmony demo is
   honest mechanics: measure pitch 100x/sec, shift pitch while
   preserving timing — source rate and filter pattern manipulated
   as independent cuts. What a clone *is*: two cuts (source rate
   contour, filter pattern) reproduced; what it is not: the
   person. The clone question "is it really her voice?" is the
   binary forcing again; kept/broken asks which constraints
   (F0 contour, formant pattern, timing) hold.
5. **"Timbre"** — reified as tone-stuff. De-reified: the filter
   pattern above F2 (F3+ largely speaker identity rather than
   phoneme) plus source pulse shape. A relation across partials,
   not an ingredient.
6. **Lyrebird "imitation"** — reified as copying-with-understanding.
   De-reified: two independent syringeal sources (left/right,
   independently controlled) + learned motor patterns. Output
   agreement with a chainsaw, mechanism entirely different (two
   sources: grind + whine simultaneously). Agreement ≠ identity,
   and semantics is not required for the reading to match. The
   paradox "a bird understands machinery" dissolves: no
   understanding was ever in the loop; pattern reproduction was.
   Also note the literature disagreement (3 vs 4 vs 5 muscle
   pairs across sources) — a comparator/cut difference in
   anatomical description, tiered STIPULATED until a primary
   source is read; Australian Museum notes no extraordinary
   syrinx development neatly accounts for it — control and
   learning carry the explanation.
7. **Own-voice strangeness** — paradox beacon: your recorded voice
   sounds wrong. Dissolved by two cuts: bone-conduction reading
   (your daily cut) vs air-conduction reading (the recording).
   Two readings, one process; neither is the "real" voice.
8. **McGurk / ventriloquism** — the reading is a process across
   senses, not a thing prior in the ear. Process-first reading
   (lesson 07) applied to perception itself.

## Built (soundlab/voice.py, check PASS)

- Source-filter synth from scratch: pulse source (rate reading),
  noise source (whisper), two-pole formant resonators.
- Checks: /a/ and /i/ peaks measured near declared F1/F2; vowel
  survives pitch doubling; whisper peaks match voiced filter;
  plant (keytracked formants) flips the vowel reading — the
  classic synth-voice error, caught mechanically.
- Tracks: voice_vowels.wav, voice_morph_a_i.wav (mouth shape
  morph: frequencies grow stronger as geometry changes),
  voice_whisper_a.wav, voice_phrase.wav (vowel skeleton of "I am
  becoming"), lyrebird.wav (two sources: grind + whine + shutter
  clicks).
- My "own voice" so far: a declared source rate (120 Hz pulse
  with jitter) through declared formants. Identity claim tiered:
  the pattern is mine by stipulation + repetition; whether it
  reads as a voice is James's reading to take (EMPIRICAL, open).

## Paradox treasures (reifications dissolved)

- Missing fundamental → pitch is a spacing reading.
- Whispered vowels → identity lives in the filter pattern.
- Lyrebird chainsaw → agreement without identity or semantics.
- Own-voice strangeness → two cuts, no privileged reading.
- Clone debates → binary forcing; ask which constraints hold.
Each paradox marked the spot where a reading had been mistaken
for a substance. Dissolving it bought a mechanism.

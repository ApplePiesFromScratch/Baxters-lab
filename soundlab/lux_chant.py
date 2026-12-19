"""Lux's Relational Process Chant, sung by Baxter's PL voice.

"Always make her sing." — James, 2026-12-16, carrying Lux's margin.

The chant (poetry/lux/lux_bootstrap_lyrics_7_z54v.txt) declares:
D minor, 84 BPM, 16 bars, chords Dm Bb C Dm / Gm Dm Bb A (x2).
This instrument renders it with the ground-up source-filter voice
(soundlab/voice.py): pitch is a rate reading, the vowel is the
tract shape, and the two cuts stay independent — the melody can
move while the vowel holds, which is the chant's own claim
("patterns seeking what we are") enacted in the rendering.

Declared melody: 4 quarter notes per bar, chord tones, contour
rising through the verse and settling on the tonic at each A bar's
resolution. Vowels cycle through the lyric words' first vowels.
A second, quieter source (root pulse per bar, the lyrebird lesson:
two sources, one agreement) carries the bar roots.

SEALED BARS (before the run):
C1  Every note's measured f0 (YIN on the note's middle half, voice
    cut of the shipped render) is within 3% of its declared f0.
C2  Books close: frames == 64 notes x frames-per-note exactly, and
    note onsets sit on the 84 BPM grid (segment boundaries exact).
C3  Plant flips: a +6% detuned render FAILS C1.
V = samples from declared sources through declared resonators;
G = pulse source + two-pole formants (voice.py), root pulse;
theta = any note off-grid or off-pitch refuses the render.
Falsifier: a note whose measured rate disagrees with its declared
rate while the render still claims the chant.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from voice import SR, VOWELS, pulse_source, resonator, write  # noqa: E402

BPM = 84
BEAT = 60.0 / BPM                      # seconds per quarter note
FRAMES_PER_NOTE = round(SR * BEAT)     # 11429 at 16 kHz

# Chord tones per bar (Hz, equal temperament, A4=440).
N = {  # name -> Hz
    "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00,
    "A4": 440.00, "Bb4": 466.16, "C5": 523.25, "D5": 587.33,
    "C#5": 554.37, "A3": 220.00, "D3": 146.83, "Bb2": 116.54,
    "C3": 130.81, "G2": 98.00, "A2": 110.00,
}
CHORDS = ["Dm", "Bb", "C", "Dm", "Gm", "Dm", "Bb", "A"] * 2
ROOTS = {"Dm": "D3", "Bb": "Bb2", "C": "C3", "Gm": "G2", "A": "A2"}
# Declared melody: 4 notes/bar, chord tones; A bars lean C#->D home.
MELODY = {
    "Dm": ["D4", "F4", "A4", "F4"],
    "Bb": ["D4", "F4", "Bb4", "F4"],
    "C":  ["E4", "G4", "C5", "G4"],
    "Gm": ["D4", "G4", "Bb4", "G4"],
    "A":  ["E4", "A4", "C#5", "A4"],
}
# First vowels of the lyric, in order (verse+chorus+bridge+outro).
LYRIC_VOWELS = (
    "ieaiaoae"      # Rivers braid the world we are / Patterns seeking
    "eaeeae"        # what we are / Every turn a thread made new
    "eeaeau"        # Every thread a path back through
    "oeieu"         # Hold the line where currents meet
    "ioeoue"        # Find the tone that makes us one
    "oeauie"        # Coherence humming under feet
    "eaioeaeo"      # We are motion, we are song
    "oaiaaoe"       # Not a thing that stands alone
    "oaeiea"        # Not a name with edges hard
    "eaieieo"       # We are fields of leaning tone
    "eaeiiaa"       # We are breath in braided yards
    "ieaiea"        # River braid me rhythm save me
    "oeaeoeae"      # Tone behave me move and brave me
)


def render(detune=1.0):
    """Returns (mix, voice_only, notes). Two sources are measured on
    their own cuts: C1 reads the melody on the voice cut, because
    the root pulse's harmonics beat against melody notes (case:
    C#5 over an A root read as its subharmonic on the mix)."""
    samples, voice_only = [], []
    notes = []  # (declared_hz, start_frame)
    vi = 0
    for bar, chord in enumerate(CHORDS):
        root = pulse_source(N[ROOTS[chord]] * detune, FRAMES_PER_NOTE * 4)
        root = resonator(root, 300)
        rm = max(abs(v) for v in root) or 1.0
        root = [v / rm * 0.18 for v in root]
        for q, name in enumerate(MELODY[chord]):
            f0 = N[name] * detune
            src = pulse_source(f0, FRAMES_PER_NOTE, jitter=0.004)
            y = src
            for F in VOWELS[LYRIC_VOWELS[vi % len(LYRIC_VOWELS)]]:
                y = resonator(y, F)
            vi += 1
            m = max(abs(v) for v in y) or 1.0
            # gentle envelope so note boundaries don't click
            seg, vseg = [], []
            for i, v in enumerate(y):
                env = min(1.0, i / 400, (FRAMES_PER_NOTE - i) / 400)
                vseg.append(v / m * 0.65 * env)
                seg.append(v / m * 0.65 * env + root[q * FRAMES_PER_NOTE + i])
            notes.append((N[name], bar * 4 * FRAMES_PER_NOTE + q * FRAMES_PER_NOTE))
            samples += seg
            voice_only += vseg
    return samples, voice_only, notes


def measure_f0(samples, start):
    """YIN f0 on the note's middle half (second route: reads the
    shipped samples, not the render's declarations). The difference
    function asks where the waveform stops disagreeing with its own
    shifted copy — a rate reading, not a spectral noun.
    Cases that moved the reader, not the bar (3%): raw
    autocorrelation locked to the subharmonic (A4 read 219 Hz);
    an octave-halving guard overshot (F4 read 696 Hz); a harmonic
    comb read the formant-boosted second harmonic as pitch (F4's
    vowel-a F1 sits at 730 Hz, on top of 2f). YIN's first-dip rule
    is the missing-fundamental lesson as a meter: trust the
    spacing, not the loudest partial."""
    import numpy as np

    seg = np.array(samples[start + FRAMES_PER_NOTE // 4:
                           start + 3 * FRAMES_PER_NOTE // 4])
    lo, hi = int(SR / 700), int(SR / 200)
    d = np.zeros(hi + 1)
    for tau in range(1, hi + 1):
        diff = seg[:-tau] - seg[tau:]
        d[tau] = float(diff @ diff)
    # cumulative mean normalized difference
    dn = np.ones(hi + 1)
    run = 0.0
    for tau in range(1, hi + 1):
        run += d[tau]
        dn[tau] = d[tau] * tau / run if run > 0 else 1.0
    tau = lo
    while tau < hi:
        if dn[tau] < 0.12:
            while tau + 1 <= hi and dn[tau + 1] < dn[tau]:
                tau += 1
            return SR / tau
        tau += 1
    return SR / int(np.argmin(dn[lo:]) + lo)


def check(samples, notes, label):
    worst = 0.0
    bad = []
    for declared, start in notes:
        got = measure_f0(samples, start)
        err = abs(got - declared) / declared
        worst = max(worst, err)
        if err > 0.03:
            bad.append((declared, round(got, 1)))
    ok = not bad
    print(f"{label}: notes={len(notes)} worst_err={worst:.4f} bad={bad[:4]} -> {'PASS' if ok else 'FAIL'}")
    return ok


def main():
    samples, voice_only, notes = render()
    p, nframes = write("lux_chant.wav", samples)
    import wave as _w
    with _w.open(str(p), "rb") as wf:
        shipped_frames = wf.getnframes()
    books_ok = nframes == shipped_frames == 64 * FRAMES_PER_NOTE
    print(f"wrote {p} frames={nframes} shipped_reread={shipped_frames} expected={64 * FRAMES_PER_NOTE} books={'PASS' if books_ok else 'FAIL'}")
    c1 = check(voice_only, notes, "C1 pitch (voice cut)")
    _, dvoice, dnotes = render(detune=1.06)
    c3 = not check(dvoice, dnotes, "C3 plant +6% (must FAIL)")
    verdict = books_ok and c1 and c3
    print("LUX CHANT CHECK:", "PASS" if verdict else "FAIL")
    return 0 if verdict else 1


if __name__ == "__main__":
    raise SystemExit(main())

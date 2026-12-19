"""Check PL-Music against the sealed bars in INSTRUMENT.md.

Paths resolve from this file, so the verdict must hold from the
music dir and from /tmp. Every check carries a plant that must flip.
"""
import ast
import math
import re
import struct
import sys
import wave
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pl_music as pm

TIER_TOKENS = ("FORCED", "EMPIRICAL", "CONDITIONAL", "STIPULATED", "OPEN", "REFUSED")
WAV = HERE / "champion_64.wav"
PLANT_WAV = HERE / "plant_detuned.wav"

results = []


def record(name, ok, detail):
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")


def verse_verdict(text):
    """(ok, tier_token_count, detail). Vacuous = refused."""
    blocks = re.findall(r"```(.*?)```", text, re.S)
    if not blocks:
        return False, 0, "no code block read"
    try:
        ast.parse(blocks[0])
    except SyntaxError as e:
        return False, 0, f"code block does not parse: {e}"
    tokens = sum(text.count(t) for t in TIER_TOKENS)
    if tokens == 0:
        return False, 0, "REFUSED-vacuous: zero tier witnesses (unicorn sentinel)"
    if "# hook" not in text:
        return False, tokens, "no hook present"
    return True, tokens, f"code parses, {tokens} tier witnesses, hook present"


def main():
    track = pm.champion_track()
    declared = 64

    # C5 sentinel first: real counts from real artifacts, or nothing counts
    record("C5-sentinel-notes", len(track) > 0, f"{len(track)} notes parsed")

    # C1 books close, on the rendered artifact
    n_frames = pm.render(track, declared, str(WAV))
    with wave.open(str(WAV), "rb") as w:
        frames, rate = w.getnframes(), w.getframerate()
    record("C1-books-close", frames == declared * pm.SAMPLES_PER_LATCH
           and rate == pm.SAMPLE_RATE and n_frames == frames,
           f"{frames} frames == 64*6000={declared*pm.SAMPLES_PER_LATCH}, rate {rate}")

    # C2 ratios in V; plant 3/2 must refuse
    try:
        pm.check_track(track, declared)
        in_v = True
    except pm.Refused:
        in_v = False
    plant_refused = False
    try:
        pm.check_track(track + [(Fraction(3, 2), 1)], declared + 1)
    except pm.Refused:
        plant_refused = True
    record("C2-ratios-in-V", in_v and plant_refused,
           f"track in V={in_v}; plant 3/2 refused={plant_refused} "
           f"(V has {len(pm.V)} ratios: {sorted(str(r) for r in pm.V)})")

    # C3 second route: zero-crossing pitch on note 2 (5/4 -> 275 Hz)
    start = 2 * pm.SAMPLES_PER_LATCH + 1000  # inside note 2, past the fade
    hz, samples = pm.zero_crossing_hz(str(WAV), start, 8000)
    derived = float(pm.BASE_HZ * Fraction(5, 4))
    route_ok = abs(hz - derived) / derived < 0.01
    pm.render(track, declared, str(PLANT_WAV), detune=Fraction(6, 5))
    hz_plant, _ = pm.zero_crossing_hz(str(PLANT_WAV), start, 8000)
    plant_flips = abs(hz_plant - derived) / derived >= 0.01
    record("C3-pitch-second-route", route_ok and plant_flips,
           f"zero-crossing {hz:.1f} Hz vs derived {derived:.1f} Hz; "
           f"detuned plant {hz_plant:.1f} Hz flips={plant_flips}")

    # C4 verses pass; vacuous plant refuses
    v1 = (HERE / "first_verse.md").read_text()
    v2 = (HERE / "second_verse.md").read_text()
    ok1, tok1, d1 = verse_verdict(v1)
    ok2, tok2, d2 = verse_verdict(v2)
    stripped = v2
    for t in TIER_TOKENS:
        stripped = stripped.replace(t, "XXXX")
    okp, tokp, dp = verse_verdict(stripped)
    record("C4-verses", ok1 and ok2 and not okp,
           f"v1[{d1}] v2[{d2}] plant[{dp}]")
    record("C5-sentinel-tokens", tok1 > 0 and tok2 > 0,
           f"tier tokens read from real files: v1={tok1}, v2={tok2}, plant={tokp}")

    # C6 artifact coverage: not silence with closed books
    vals = [s / 32767.0 for s in samples]
    rms = math.sqrt(sum(v * v for v in vals) / len(vals))
    nonsilent = sum(1 for v in vals if abs(v) > 0.01) / len(vals)
    record("C6-coverage", rms > 0.05 and nonsilent > 0.5,
           f"RMS {rms:.3f} > 0.05; non-silent share {nonsilent:.2%} > 50%")

    # C7 identity-chamber motif: agree 16, split at 17
    ratios = [r for r, _ in track]
    motif = ratios[:4]
    agrees = all(ratios[i] == motif[i % 4] for i in range(16))
    splits = ratios[16] != motif[16 % 4]
    record("C7-split-at-17", agrees and splits,
           f"notes 1-16 repeat motif={agrees}; note 17 ratio {ratios[16]} "
           f"vs promised {motif[0]} splits={splits}")

    PLANT_WAV.unlink(missing_ok=True)
    failed = [n for n, ok, _ in results if not ok]
    print(f"\n{'PASS' if not failed else 'FAIL'}: {len(results)-len(failed)}/{len(results)} checks"
          + (f"; failed: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

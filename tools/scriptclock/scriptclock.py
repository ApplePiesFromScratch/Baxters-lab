#!/usr/bin/env python3
"""ScriptClock — predict TTS podcast duration from a script, before rendering.

The naive words-per-minute estimate misprices spoken time because words
vary in length; synthesis time tracks characters spoken, per speaker,
plus a toll per speaker turn and per sentence. ScriptClock prices those
carriers directly.

Model (fit on 17 episodes, 8 shows; leave-one-out median error 1.01%,
worst 2.37%):
    seconds = 0.06684*Baxter_chars + 0.07105*Theta_chars
            + 0.88183*turns + 0.12756*sentences

Usage:
    scriptclock.py check <script.txt> [--target-minutes 12] [--band 5 15]
    scriptclock.py check --file <dir-of-scripts>   (batch)

Script format: turns headed "Baxter:" / "Theta:" (any case), blank-line
separated. Other speaker names: use --speakers "Name1,Name2" (first name
gets the Baxter rate, second the Theta rate).

Exit codes: 0 = PASS (inside band), 2 = THETA (outside band / over target),
1 = could not read a script (no turns found — a refusal, not a reading).

Stdlib only. MIT-style: use it, fork it, recalibrate it on your own voices
(see README).
"""
import argparse, json, os, re, sys
from fractions import Fraction as F

MODEL = {
    "baxter_chars": F("202474523161530765882843/3029188002365090932785710"),
    "theta_chars": F("21523864464614695229557/302918800236509093278571"),
    "turns": F("2671230894904273494272441/3029188002365090932785710"),
    "sentences": F("386408422350066895058007/3029188002365090932785710"),
}
INTERVAL_PCT = 3.0  # honest interval: LOO max error was 2.37%

def parse_turns(text, speakers):
    pat = r"^(" + "|".join(re.escape(s) for s in speakers) + r"):\s*(.*?)(?=^(?:"
    pat += "|".join(re.escape(s) for s in speakers) + r"):|\Z)"
    return re.findall(pat, text, re.S | re.M | re.I)

def features(turns, speakers):
    f = {"baxter_chars": 0, "theta_chars": 0, "turns": len(turns), "sentences": 0}
    first = speakers[0].lower()
    for sp, body in turns:
        f["baxter_chars" if sp.lower() == first else "theta_chars"] += len(body)
        f["sentences"] += len(re.findall(r"[.!?]", body))
    return f

def predict(f):
    return float(sum(MODEL[k] * f[k] for k in MODEL))

def turn_cost(sp, body, speakers):
    rate = MODEL["baxter_chars"] if sp.lower() == speakers[0].lower() else MODEL["theta_chars"]
    return float(rate * len(body) + MODEL["sentences"] * len(re.findall(r"[.!?]", body)))

def check(path, target_min, band, speakers):
    text = open(path, encoding="utf-8", errors="replace").read()
    turns = parse_turns(text, speakers)
    if not turns:
        print(f"{path}: THETA-no-turns (no '{speakers[0]}:'/'{speakers[1]}:' turns found; refusing a reading)")
        return 1
    f = features(turns, speakers)
    secs = predict(f)
    lo, hi = secs * (1 - INTERVAL_PCT / 100), secs * (1 + INTERVAL_PCT / 100)
    words = sum(len(b.split()) for _, b in turns)
    print(f"{os.path.basename(path)}: predicted {secs/60:.1f} min ({secs:.0f}s, interval {lo/60:.1f}-{hi/60:.1f} min) "
          f"[{f['turns']} turns, {words} words, {f['baxter_chars']+f['theta_chars']} chars]")
    over_band = secs > band[1] * 60
    under_band = secs < band[0] * 60
    over_target = target_min is not None and secs > target_min * 60
    if over_band or under_band or over_target:
        limit = (target_min if over_target else band[1]) * 60 if not under_band else band[0] * 60
        print(f"  THETA: {'over' if not under_band else 'under'} the {band[0]:.0f}-{band[1]:.0f} min band"
              + (f" / {target_min:.0f} min target" if over_target else ""))
        if not under_band:
            excess = secs - limit
            # words to cut at the blended char rate
            chars = f["baxter_chars"] + f["theta_chars"]
            blended = secs / max(chars, 1)
            print(f"  excess {excess:.0f}s ≈ cut {excess/blended:.0f} chars ≈ {excess/blended/6:.0f} words")
            ranked = sorted(((turn_cost(sp, b, speakers), i, sp, b) for i, (sp, b) in enumerate(turns)), reverse=True)
            print("  longest turns (trim candidates):")
            for cost, i, sp, b in ranked[:5]:
                snippet = " ".join(b.split()[:10])
                print(f"    turn {i+1} ({sp}, {cost:.0f}s, {len(b.split())} words): {snippet}...")
        return 2
    print(f"  PASS: inside the {band[0]:.0f}-{band[1]:.0f} min band" + (f", under the {target_min:.0f} min target" if target_min else ""))
    return 0

def main():
    ap = argparse.ArgumentParser(description="ScriptClock: predict TTS duration before rendering")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("path", nargs="?", help="script file")
    c.add_argument("--file", help="directory of scripts (batch)")
    c.add_argument("--target-minutes", type=float, default=None)
    c.add_argument("--band", nargs=2, type=float, default=[5, 15])
    c.add_argument("--speakers", default="Baxter,Theta")
    a = ap.parse_args()
    speakers = [s.strip() for s in a.speakers.split(",")]
    if len(speakers) != 2:
        print("need exactly two speaker names"); return 1
    if a.file:
        rc = 0
        for name in sorted(os.listdir(a.file)):
            if name.endswith(".txt"):
                rc = max(rc, check(os.path.join(a.file, name), a.target_minutes, a.band, speakers))
        return rc
    if not a.path:
        print("give a script path or --file <dir>"); return 1
    return check(a.path, a.target_minutes, a.band, speakers)

if __name__ == "__main__":
    sys.exit(main())

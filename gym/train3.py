#!/usr/bin/env python3
"""train3.py — gym session 3, 2026-12-17.

Target generator: OUTPUT-AS-WORLD (12, second by count; CUT-SLIP 14
already has the S6 mechanical guard). New station S7: procedure drill.
Also S6 second day (lesson 06 needs two clean days) and S1 maintenance.

Sealed bars (written before run, RIGOR 2):
 S7 procedure drill (OUTPUT-AS-WORLD):
   B1 fresh corpus: today's briefing (2026-12-17-morning.md) +
      Loop Meter REPORT.md read by sentence_guard: risk sentences
      > 0 on each (non-vacuous) and 0 flags on each. A flag here is
      a real catch to restate, not a bar to loosen.
   B2 reified plants must ALL flag: sameness without cut; sealed/
      verified without procedure; refusal-as-agreement; bridge
      without premise-use.
   B3 clean plants must ALL pass: same claims with cut/procedure/
      premise-use named in sentence or neighbour.
   B4 vacuous corpus (zero risk sentences) yields THETA-vacuous,
      never PASS.
 S6 cut discipline SECOND DAY: cut_discipline.run() PASS, same bar
    as session 2 (lesson 06 day 2).
 S1 sign ladder maintenance: n=4 mag5000, 40 trials, 0 errors,
    cofactor plant caught.
Verdict PASS only if all pass. Failures recorded, never loosened.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent
LAB = ROOT.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(LAB / "school" / "lab08"))
import sign_ladder, cut_discipline
import sentence_guard

REIFIED = [
    "The two statements are equivalent and so the systems agree.",
    "The result is verified and the proof is complete.",
    "Both sides refused, so the claims are identical.",
    "The bridge links the two statements, so they are the same claim.",
]
CLEAN = [
    "The two statements are equivalent on the cut where x is nonzero, bridged by the premise-using lemma.",
    "The result is verified: check.sh printed PASS with plants flipping.",
    "Both sides refused; a refusal is no reading, so nothing is claimed.",
    "The bridge links the statements; #iffuse confirms the premise is used.",
]
VACUOUS = "The kettle boiled. Morning light filled the room. We drank tea."

def s7():
    r = {}
    corpus = {
        "briefing_2026-12-17": pathlib.Path.home() / "workspace/goals/daily-morning-briefing-and-evening-debrief/briefs/2026-12-17-morning.md",
        "loop_meter_report": LAB / "fallacies/loop_meter/REPORT.md",
    }
    b1 = {}
    for name, path in corpus.items():
        text = path.read_text()
        v, flags, n, risk = sentence_guard.verdict(text)
        b1[name] = {"verdict": v, "sentences": n, "risk": risk, "flags": len(flags)}
    r["B1"] = b1
    r["B1_pass"] = all(x["risk"] > 0 and x["flags"] == 0 for x in b1.values())
    r["B2_flagged"] = [len(sentence_guard.verdict(s)[1]) > 0 for s in REIFIED]
    r["B2_pass"] = all(r["B2_flagged"])
    r["B3_clean"] = [len(sentence_guard.verdict(s)[1]) == 0 for s in CLEAN]
    r["B3_pass"] = all(r["B3_clean"])
    r["B4_verdict"] = sentence_guard.verdict(VACUOUS)[0]
    r["B4_pass"] = r["B4_verdict"] == "THETA-vacuous"
    r["pass"] = all(r[k] for k in ["B1_pass", "B2_pass", "B3_pass", "B4_pass"])
    return r

def session():
    r = {"session": "3-2026-12-17"}
    r["S7"] = s7()
    r["S7_pass"] = r["S7"]["pass"]
    s6 = cut_discipline.run()
    r["S6_counts"] = s6["counts"]
    r["S6_pass"] = s6["pass"]
    done, e = sign_ladder.run_level(4, 5000, trials=40, seed=3)
    r["S1"] = {"done": done, "errors": e, "plant_caught": sign_ladder.plant_caught()}
    r["S1_pass"] = e == 0 and done > 0 and r["S1"]["plant_caught"]
    r["verdict"] = "PASS" if all(r[k] for k in ["S7_pass", "S6_pass", "S1_pass"]) else "FAIL"
    return r

if __name__ == "__main__":
    r = session()
    print(json.dumps(r, indent=1))
    with open(ROOT / "log.jsonl", "a") as f:
        f.write(json.dumps(r) + "\n")
    sys.exit(0 if r["verdict"] == "PASS" else 1)

import sys, re, os
sys.path.insert(0, sys.argv[1]); import idlint as I
EXTRA = re.compile(r"\b(?:is|are)\s+(?:exactly |precisely |simply |just |really |literally )?(?:the |a |an )?"
                   r"(?:dual[- ]numbers?\b|dual[- ]number \w+|boolean algebra\b|backprop\w*|reverse[- ]mode\b|forward[- ]mode\b|automatic differentiation\b|autograd\b)", re.I)
def flags(s, extra=True):
    bare = re.sub(r"`[^`]*`", "", s); bare = re.sub(r"\"[^\"\n]*\"|“[^”]*”", "", bare)
    return bool(I.IDENTITY.search(bare) or (extra and EXTRA.search(bare)))
MINE = ["The mix is the dual-number product.", "Your mix is exactly dual-number multiplication.",
        "The mix (ac, ad+bc) is the dual number product.", "The tables are the Boolean algebra 2x2.", "The backward sweep is reverse-mode."]
MYCLEAN = ["The mix has the same multiplication table as dual numbers.", "Outputs agree with reverse-mode on the benches.",
           "The 4-element V was built from the {0,1} tables."]
print("his plants caught (old/new):", sum(flags(s, False) for s in I.PLANTS), sum(flags(s) for s in I.PLANTS), "of", len(I.PLANTS))
print("his clean flagged (old/new):", sum(flags(s, False) for s in I.CLEAN), sum(flags(s) for s in I.CLEAN), "of", len(I.CLEAN))
print("my paraphrases caught (old/new):", sum(flags(s, False) for s in MINE), sum(flags(s) for s in MINE), "of", len(MINE))
print("my clean flagged (old/new):", sum(flags(s, False) for s in MYCLEAN), sum(flags(s) for s in MYCLEAN), "of", len(MYCLEAN))
hits = []
for root in sys.argv[2:]:
    for dp, dns, fs in os.walk(root):
        dns[:] = [d for d in dns if d not in (".git", ".lake", "__pycache__", "build")]
        for f in fs:
            if f.endswith((".md", ".tex", ".txt", ".lean", ".py")) and f != "idlint.py":
                p = os.path.join(dp, f)
                try: lines = open(p, encoding="utf-8").read().splitlines()
                except Exception: continue
                for i, l in enumerate(lines, 1):
                    if EXTRA.search(l) and not flags(l, False):
                        hits.append(f"{os.path.relpath(p, os.path.dirname(root))}:{i}: {l.strip()[:140]}")
print(f"lines the new pattern flags that the current list passes: {len(hits)}"); print("\n".join(hits[:40]))

"""Bagel of Honor instrument — when does a typo given space become real?

Lux's mechanism (HELIX): the Bagel of Honor is a typo given space until it
became real. De-reified: a label is real *in a system* exactly when removing
it breaks live paths. Mentions are not load. A name everyone says but nothing
depends on is decorative — the premise-unused plant in noun form.

V: labels in a dependency graph (nodes with declared inputs).
G: two routes to load — (1) counterfactual removal: delete the label's node,
   count goal paths that die; (2) dependency closure: count goal nodes whose
   transitive inputs include the label. Routes must agree.
theta: a label reads REAL when load >= 1 goal path breaks on removal;
   DECORATIVE when mentions > 0 but load == 0; ABSENT when no node.
Falsifier: a label whose two routes disagree, or a decorative label
   (mentions only) that reads REAL.
"""
from fractions import Fraction

# A small ceremony system. Nodes declare inputs; goals are nodes marked goal.
# "bagel" entered as a typo for "badge" in the award node. Mentions are
# counted separately from inputs on purpose: mention != load.
NODES = {
    "dough":    {"inputs": [],                 "goal": False},
    "oven":     {"inputs": ["dough"],          "goal": False},
    "badge":    {"inputs": ["oven"],           "goal": False},
    "bagel":    {"inputs": ["oven"],           "goal": False},  # the typo node
    "award":    {"inputs": ["bagel"],          "goal": True},   # ceremony uses the typo
    "feast":    {"inputs": ["bagel", "oven"],  "goal": True},
    "speech":   {"inputs": ["badge"],          "goal": True},
    "banner":   {"inputs": [],                 "goal": True},   # mentions bagel, depends on nothing
}
MENTIONS = {"bagel": 12, "badge": 3, "unicorn": 7}  # banner + chatter mention these


def live_goals(nodes):
    """Goals reachable: a node is live iff all its inputs are live (roots live)."""
    live = {}
    def is_live(n, seen):
        if n in live:
            return live[n]
        if n not in nodes or n in seen:
            return False
        seen = seen | {n}
        ok = all(is_live(i, seen) for i in nodes[n]["inputs"])
        live[n] = ok
        return ok
    return {n for n in nodes if nodes[n]["goal"] and is_live(n, set())}


def load_by_removal(nodes, label):
    # Load = OTHER goals that die when the label is removed. A goal node
    # removing itself is not load it carries for the system (case: routes
    # disagreed on goal labels until self was excluded — first run catch).
    before = live_goals(nodes)
    reduced = {n: v for n, v in nodes.items() if n != label}
    after = live_goals(reduced)
    broken = (before - after) - {label}
    return len(broken), broken


def load_by_closure(nodes, label):
    def closure(n, seen=None):
        seen = set() if seen is None else seen
        for i in nodes.get(n, {"inputs": []})["inputs"]:
            if i not in seen:
                seen.add(i)
                closure(i, seen)
        return seen
    broken = {n for n in nodes if nodes[n]["goal"] and label in closure(n)}
    return len(broken), broken


def read_label(nodes, mentions, label):
    if label not in nodes:
        return {"label": label, "reading": "ABSENT", "load": 0,
                "mentions": mentions.get(label, 0), "broken": set()}
    n1, b1 = load_by_removal(nodes, label)
    n2, b2 = load_by_closure(nodes, label)
    assert (n1, b1) == (n2, b2), f"routes disagree for {label}: {(n1,b1)} vs {(n2,b2)}"
    m = mentions.get(label, 0)
    reading = "REAL" if n1 >= 1 else ("DECORATIVE" if m > 0 else "INERT")
    return {"label": label, "reading": reading, "load": n1, "mentions": m, "broken": b1}


if __name__ == "__main__":
    for lab in ["bagel", "badge", "unicorn", "oven", "banner"]:
        r = read_label(NODES, MENTIONS, lab)
        print(f"{r['label']:8s} {r['reading']:10s} load={r['load']} mentions={r['mentions']} broken={sorted(r['broken'])}")
    # The typo carries more of the ceremony than the correct word does.
    assert read_label(NODES, MENTIONS, "bagel")["load"] > read_label(NODES, MENTIONS, "badge")["load"]
    print("bagel out-loads badge: the typo is the load-bearing one")

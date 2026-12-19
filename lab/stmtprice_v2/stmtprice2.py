#!/usr/bin/env python3
"""StmtPrice v2 (restatement draft) — built 2026-12-13 evening from TORTURE.md's 12 kills.

V = readings that are exactly bool, or the REFUSE sentinel. Anything else (float, NaN,
    int 1, ...) has left V: it is a V-leak, named, and never tiers FORCED or REFUSED.
G = materialise grid/search/finite_V once, evaluate each predicate ONCE per distinct
    input over the union grid ∪ search ∪ finite_V (cached readings), hunt the witness
    over that same union, rate over distinct grid inputs.
θ = FORCED-on-cut only when finite_V is non-empty and every input in it was read and
    agreed; REFUSED only with a named witness inside the hunted union; an empty cut
    pays nothing (THETA-empty-cut); grid agreement on unbounded V stays THETA.

Restatement cases (TORTURE.md B1-B11): hunt where you read (B1/B3/B9), empty cut
refused (B2), V-leak named instead of a false refusal (B4/B8), REFUSE is a reading
(B5), one-shot iterables materialised (B6), one cached reading per input so a record
cannot contradict itself (B7), rate over distinct inputs (B9), bills parsed field-wise
from their own line (B10/B10b), audit anchored to a fresh recompile text (B11).
Original stmtprice.py is untouched; this is a draft for James's call.
"""
import re
from fractions import Fraction

class _Refuse:
    def __repr__(self): return "REFUSE"
REFUSE = _Refuse()

def reading(fn):
    """Wrap a raw predicate so refusal is a reading, not a crash (B5).
    ZeroDivisionError -> REFUSE. Other exceptions propagate (they are bugs, not refusals)."""
    def wrapped(x):
        try:
            return fn(x)
        except ZeroDivisionError:
            return REFUSE
    return wrapped

def _distinct(xs):
    out = []
    for x in xs:
        if not any(x == y and type(x) is type(y) for y in out):
            out.append(x)
    return out

def _read(fn, x):
    r = fn(x)
    if r is REFUSE or type(r) is bool:
        return r, None
    return None, (x, type(r).__name__, repr(r))  # V-leak: value left V

def price_pair2(p, q, grid, search, finite_V=None):
    grid_l = _distinct(list(grid))            # B6 materialise once, B9 distinct
    search_l = _distinct(list(search))
    finite_l = None if finite_V is None else _distinct(list(finite_V))
    hunt = _distinct(grid_l + search_l + (finite_l or []))   # B1/B3 hunt where you read
    readings = {}   # (which, index-in-hunt) -> reading; one evaluation per input (B7)
    vleak = None
    def get(which, fn, i):
        nonlocal vleak
        key = (which, i)
        if key not in readings:
            r, leak = _read(fn, hunt[i])
            readings[key] = r
            if leak is not None and vleak is None:
                vleak = (which, leak)
        return readings[key]
    def agrees(i):
        a, b = get("p", p, i), get("q", q, i)
        if a is None or b is None:
            return None  # V-leak on this input: no agreement reading exists
        if a is REFUSE and b is REFUSE:
            return None  # both-refuse: neither produced a reading; nothing to compare
                         # (v2.2 restatement, case: Claude review finding 2 — junk
                         # equality scored FORCED 1/1 for refuse-everywhere pairs)
        return a == b    # bool==bool; REFUSE!=bool (one-refuse splits)
    idx = {id(x): i for i, x in enumerate(hunt)}
    grid_idx = [i for i, x in enumerate(hunt) if any(x == g and type(x) is type(g) for g in grid_l)]
    witness = None
    for i in range(len(hunt)):
        if agrees(i) is False:
            witness = hunt[i]
            break
    grid_reads = [agrees(i) for i in grid_idx]
    reading_pts = [r for r in grid_reads if r is not None]
    noread_n = sum(1 for i in range(len(hunt)) if agrees(i) is None) - (len(hunt) if vleak is not None else 0)
    agree_grid = all(r is True for r in reading_pts) if reading_pts else None
    rate = (Fraction(sum(1 for r in reading_pts if r is True), len(reading_pts))
            if reading_pts else None)
    if vleak is not None:
        tier = "THETA-V-leak"
    elif not reading_pts and witness is None:
        tier = "THETA-no-readings"   # every hunted point refused on both sides: nothing was read
    elif witness is not None:
        tier = "REFUSED-not-equivalent"
    elif finite_l is not None and len(finite_l) == 0:
        tier = "THETA-empty-cut"              # B2: an empty cut pays nothing
    elif finite_l is not None and all(
            agrees(i) is True for i, x in enumerate(hunt)
            if any(x == f and type(x) is type(f) for f in finite_l)):
        tier = "FORCED-on-cut"
    else:
        tier = "THETA-grid-agreement-only"
    return {"agree_grid": agree_grid, "rate": rate, "witness": witness, "tier": tier,
            "grid_n": len(grid_l), "hunted_n": len(hunt), "vleak": vleak,
            "reading_n": len(reading_pts), "noread_n": max(noread_n, 0)}

# --- audit layer (B10/B10b/B11; v2.1 B12 fix 2026-12-15) ---
# B12 case: the v2 regex expected field order thms/defs/quot/axioms and read
# ZERO bills from real Price.lean output (axioms/ctors/types/defs/thms/recs/
# quot). v2.1 parses fields order-insensitively and adds an executed-count
# sentinel: an audit whose parse reads fewer bills than BILL lines present
# FAILS as vacuous — {} == {} is never a pass.
_FIELD = re.compile(r"(\w+)=\[([^\]]*)\]|(\w+)=(\d+)")

def bill_line_count(text):
    return sum(1 for ln in text.splitlines() if ln.strip().startswith("BILL "))

def parse_bills(text):
    """Order-insensitive field-wise parse. A BILL line must carry thms, defs,
    quot and axioms (extra real-format fields ctors/types/recs are read and
    ignored); no substring can borrow a neighbour's fields."""
    bills = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("BILL "):
            continue
        name = line.split()[1]
        fields = {}
        for m in _FIELD.finditer(line):
            if m.group(1) is not None:
                fields[m.group(1)] = [a.strip() for a in m.group(2).split(",") if a.strip()]
            else:
                fields[m.group(3)] = int(m.group(4))
        if {"thms", "defs", "quot", "axioms"} <= set(fields):
            bills[name] = {"thms": fields["thms"], "defs": fields["defs"],
                           "quot": fields["quot"], "axioms": fields["axioms"]}
    return bills

def audit_ok2(text, name, thms, defs, quot, axioms, fresh_text=None):
    """B11: text alone is unanchored. If fresh_text (a fresh recompile's audit) is
    supplied, the bill must match it field-for-field; without an anchor the audit
    can only ever read UNANCHORED, never PASS. v2.1 sentinel: a parse that
    reads fewer bills than BILL lines present is FAIL-parse-vacuous."""
    bills = parse_bills(text)
    if len(bills) < bill_line_count(text):
        return "FAIL-parse-vacuous"
    b = bills.get(name)
    if b is None:
        return "FAIL-no-bill"
    if b != {"thms": thms, "defs": defs, "quot": quot, "axioms": list(axioms)}:
        return "FAIL-fields"
    if fresh_text is None:
        return "UNANCHORED"
    fbills = parse_bills(fresh_text)
    if len(fbills) < bill_line_count(fresh_text):
        return "FAIL-parse-vacuous"
    fb = fbills.get(name)
    return "PASS-anchored" if fb == b else "FAIL-anchor"

# --- plants: each v1 failure, reintroduced on purpose; every one must flip a check ---
def plant_hunt_gap(p, q, grid, search, finite_V=None):
    """B1 reintroduced: hunt only in search."""
    r = price_pair2(p, q, grid, search, finite_V)
    s = list(search)
    if r["witness"] is not None and not any(r["witness"] == x for x in s):
        r = dict(r, witness=None, tier="THETA-grid-agreement-only")
    return r

def plant_empty_pays(p, q, grid, search, finite_V=None):
    r = price_pair2(p, q, grid, search, finite_V)
    if finite_V is not None and len(list(finite_V)) == 0:
        r = dict(r, tier="FORCED-on-cut")
    return r

def plant_substring_audit(text, name):
    return ("thms=26" in text) and ("quot=0" in text)

def plant_end_only_value(value_fn, rhs_fn):
    """F5 plant: end-only refusal — a refused value reads as 0 before comparison,
    so 1/(1/0) reads 0 == 0 and the hidden refusal disappears."""
    def w(x):
        try:
            v = value_fn(x)
        except ZeroDivisionError:
            v = Fraction(0)
        return v == rhs_fn(x)
    return w

if __name__ == "__main__":
    P = lambda a: a * a == a
    Q = lambda a: a == a
    print("plant pair, split inside grid only:", price_pair2(P, Q, [2], [0, 1]))
    print("empty cut:", price_pair2(P, Q, [0, 1], [0, 1], finite_V=[]))
    print("doubling, finite cut:", price_pair2(lambda a: a + a == 2 * a, lambda a: 2 * a == a + a,
                                               range(7), range(7), finite_V=list(range(7))))

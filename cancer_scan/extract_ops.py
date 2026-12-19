#!/usr/bin/env python3
"""Operation extraction for cancer-scan v2. Read-only on the frozen
framework repo. Paths resolve from this file / home, never cwd.

Two extractions, both anchored in the real shipped files:
1. v1-procedure re-derivation: the exact regex extraction v1 used
   (corpus_framework.py), recomputed fresh so the 12 sampled claims
   reconcile with results_framework.json by procedure, not by copy.
2. AST enrichment: carriers/*.py parsed as AST; each sampled fragment
   is mapped to its full carrier record (claim text folded from string
   literals, check name, carrier V/G/theta, insight, breaks), and each
   cited check name is mapped to its @check function in
   carrierlib/checks/*.py with file:line, helpers it calls, and the
   tier literal it returns.

Parser audit (seal V2-B4): fields are read by AST keyword name,
independent of order. Plants: a reorder plant built from a real record
parses to the same record; a dropped-check-field plant flips the audit.
"""
import ast
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FW = Path.home() / "workspace/james-repos/framework"
CARRIERS = FW / "carriers/carriers"
CHECKS = FW / "carriers/carrierlib/checks"
FINITE = FW / "carriers/carrierlib/finite.py"

EQ_WORDS = re.compile(
    r"(=|equiv|identical|same as|isomorph|iff|exactly|unique|forces|equals)",
    re.IGNORECASE)


# ---------------------------------------------------------------- v1 procedure
def v1_extract():
    """v1's exact extraction procedure (corpus_framework.extract_claims),
    recomputed on the shipped files."""
    claims = []
    for f in sorted(CARRIERS.glob("*.py")):
        text = f.read_text(errors="ignore")
        for m in re.finditer(r'claim="([^"]+)"', text):
            claims.append({"file": f.name, "text": m.group(1), "kind": "claim"})
        for m in re.finditer(r'insight=\((.*?)\)', text, re.S):
            body = " ".join(re.findall(r'"([^"]*)"', m.group(1)))
            for sent in re.split(r"(?<=[.;])\s+", body):
                if len(sent) > 25:
                    claims.append({"file": f.name, "text": sent.strip(),
                                   "kind": "insight"})
    eq = [c for c in claims if EQ_WORDS.search(c["text"])]
    step = max(1, len(eq) // 12)
    sample = eq[::step][:12]
    return claims, eq, sample


# ---------------------------------------------------------------- AST carriers
def _const_str(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _dict_call_fields(node):
    """dict(...) call -> {keyword: node} by name, order-independent."""
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "dict"):
        return None
    return {kw.arg: kw.value for kw in node.keywords if kw.arg}


def parse_carriers():
    """All carrier records from carriers/*.py via AST."""
    records = []
    for f in sorted(CARRIERS.glob("*.py")):
        if f.name == "__init__.py":
            continue
        src = f.read_text(errors="ignore")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            fields = _dict_call_fields(node)
            if not fields or "key" not in fields or "id" not in fields:
                continue
            rec = {"file": f.name, "line": node.lineno,
                   "key": _const_str(fields.get("key")),
                   "id": fields["id"].value if isinstance(
                       fields.get("id"), ast.Constant) else None,
                   "V": _const_str(fields.get("V")),
                   "G": _const_str(fields.get("G")),
                   "theta": _const_str(fields.get("theta")),
                   "insight": _const_str(fields.get("insight")),
                   "forces": [], "breaks": []}
            for slot in ("forces", "breaks"):
                lst = fields.get(slot)
                if isinstance(lst, ast.List):
                    for elt in lst.elts:
                        ef = _dict_call_fields(elt)
                        if ef is None:
                            continue
                        rec[slot].append({
                            "claim": _const_str(ef.get("claim")),
                            "check": _const_str(ef.get("check")),
                            "cite": _const_str(ef.get("cite")),
                            "line": elt.lineno})
            records.append(rec)
    return records


def _norm(s):
    return " ".join((s or "").split())


def map_sample(sample, records):
    """Map each sampled fragment to its full carrier record + cited check."""
    mapped = []
    for i, c in enumerate(sample):
        frag = _norm(c["text"])
        hit = None
        if c["kind"] == "claim":
            for rec in records:
                if rec["file"] != c["file"]:
                    continue
                for slot in ("forces", "breaks"):
                    for e in rec[slot]:
                        if e["claim"] and _norm(e["claim"]).startswith(
                                frag[:40]):
                            hit = (rec, slot, e)
                            break
                    if hit:
                        break
                if hit:
                    break
        else:  # insight sentence
            for rec in records:
                if rec["file"] != c["file"]:
                    continue
                if rec["insight"] and frag[:50] in _norm(rec["insight"]):
                    hit = (rec, "insight", None)
                    break
        if hit is None:
            mapped.append({"index": i, "fragment": c, "mapped": False})
            continue
        rec, slot, entry = hit
        if entry is not None:
            full_claim = entry["claim"]
            check_name = entry["check"]
            claim_line = entry["line"]
        else:
            full_claim = rec["insight"]
            check_name = None
            claim_line = rec["line"]
        mapped.append({
            "index": i, "fragment": c, "mapped": True,
            "carrier_file": rec["file"], "carrier_line": rec["line"],
            "carrier_key": rec["key"], "carrier_id": rec["id"],
            "V": rec["V"], "G": rec["G"], "theta": rec["theta"],
            "slot": slot, "claim_line": claim_line,
            "full_claim": full_claim, "check_name": check_name,
            "forces_checks": [e["check"] for e in rec["forces"]],
            "breaks": rec["breaks"]})
    return mapped


# ---------------------------------------------------------------- AST checks
def parse_checks():
    """@check("name") functions in carrierlib/checks/*.py via AST."""
    checks = {}
    for f in sorted(CHECKS.glob("*.py")):
        if f.name == "__init__.py":
            continue
        src = f.read_text(errors="ignore")
        tree = ast.parse(src)
        helpers = {}
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                helpers[node.name] = {"file": f.name, "line": node.lineno,
                                      "end": node.end_lineno}
        for node in tree.body:
            if not isinstance(node, ast.FunctionDef):
                continue
            for dec in node.decorator_list:
                if (isinstance(dec, ast.Call)
                        and isinstance(dec.func, ast.Name)
                        and dec.func.id == "check" and dec.args
                        and isinstance(dec.args[0], ast.Constant)):
                    name = dec.args[0].value
                    calls = sorted({n.func.id for n in ast.walk(node)
                                    if isinstance(n, ast.Call)
                                    and isinstance(n.func, ast.Name)})
                    tier = None
                    for n in ast.walk(node):
                        if isinstance(n, ast.Return) and isinstance(
                                n.value, ast.Tuple) and len(n.value.elts) >= 2:
                            t = _const_str(n.value.elts[1])
                            if t:
                                tier = t
                    checks[name] = {
                        "name": name, "file": f.name, "line": node.lineno,
                        "end": node.end_lineno, "calls": calls,
                        "returned_tier": tier,
                        "helpers_in_file": {h: helpers[h] for h in calls
                                            if h in helpers},
                        "source": ast.get_source_segment(src, node)}
    return checks


def finite_helpers():
    src = FINITE.read_text(errors="ignore")
    tree = ast.parse(src)
    out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            out[node.name] = {"file": "finite.py", "line": node.lineno,
                              "end": node.end_lineno}
    return out


# ---------------------------------------------------------------- parser audit
def audit_records(records):
    """Audit: sampled mapping needs records with claim+check resolvable.
    Pass requires count > 0 (empty audit is a failed audit)."""
    both = [e for rec in records for e in rec["forces"] + rec["breaks"]
            if e["claim"] and e["check"]]
    return {"records_with_claim_and_check": len(both),
            "carrier_records": len(records),
            "pass": len(both) > 0 and len(records) > 0}


def parser_plants(records):
    """Reorder + dropped-field plants built from a real record."""
    real = next(e for rec in records for e in rec["forces"]
                if e["claim"] and e["check"])
    # reorder plant: same real values, check keyword before claim
    src_reordered = "dict(check=%r, claim=%r)" % (real["check"],
                                                  real["claim"])
    node = ast.parse(src_reordered).body[0].value
    fields = _dict_call_fields(node)
    reordered = {"claim": _const_str(fields.get("claim")),
                 "check": _const_str(fields.get("check"))}
    reorder_invariant = (reordered["claim"] == real["claim"]
                         and reordered["check"] == real["check"])
    # naive order-dependent regex parser flips on the reorder plant.
    # Restatement case (2026-12-19, first v2 run): the plant source was
    # built with %r (single quotes) while the naive regex expects the
    # double-quoted real format, so the plant never engaged and
    # naive_order_parser_flips read False. Plant rebuilt in the real
    # double-quoted format via json.dumps; bar unmoved.
    naive = re.search(r'dict\(claim="([^"]+)",\s*check="([^"]+)"\)',
                      'dict(claim=%s, check=%s)' % (
                          json.dumps(real["claim"]),
                          json.dumps(real["check"])))
    naive_reordered = re.search(
        r'dict\(claim="([^"]+)",\s*check="([^"]+)"\)',
        'dict(check=%s, claim=%s)' % (json.dumps(real["check"]),
                                      json.dumps(real["claim"])))
    naive_flips = naive is not None and naive_reordered is None
    # dropped-field plant: remove the check field -> audit count drops
    base = audit_records(records)
    mutated = json.loads(json.dumps(records))
    dropped = False
    for rec in mutated:
        for e in rec["forces"]:
            if e["claim"] and e["check"] and not dropped:
                e["check"] = None
                dropped = True
    after = audit_records(mutated)
    drop_flips = (after["records_with_claim_and_check"]
                  == base["records_with_claim_and_check"] - 1)
    return {"real_record": {"claim": real["claim"][:60],
                            "check": real["check"]},
            "reorder_invariant": reorder_invariant,
            "naive_order_parser_flips": naive_flips,
            "dropped_field_flips_audit": drop_flips,
            "audit_base": base, "audit_after_drop": after}


def extract_all():
    claims, eq, sample = v1_extract()
    v1 = json.loads((HERE / "results_framework.json").read_text())
    v1_sample_texts = [e["claim"] for e in v1["entries"]
                       if e["id"].startswith("F-sample")]
    records = parse_carriers()
    mapped = map_sample(sample, records)
    checks = parse_checks()
    for m in mapped:
        names = []
        if m.get("check_name"):
            names.append(m["check_name"])
        names += [n for n in m.get("forces_checks", []) if n]
        m["cited_checks"] = [
            {"name": n, "file": checks[n]["file"], "line": checks[n]["line"],
             "end": checks[n]["end"], "returned_tier": checks[n]["returned_tier"],
             "calls": checks[n]["calls"],
             "helpers_in_file": checks[n]["helpers_in_file"]}
            for n in dict.fromkeys(names) if n in checks]
    return {"claims_total": len(claims), "claims_eq": len(eq),
            "sampled": len(sample),
            "sample_texts_match_v1": [c["text"] for c in sample]
            == v1_sample_texts,
            "v1_counts": {"claims_total": v1["claims_total"],
                          "claims_extracted": v1["claims_extracted"],
                          "sampled": v1["sampled"]},
            "carrier_records": len(records),
            "checks_found": len(checks),
            "finite_helpers": finite_helpers(),
            "mapped": mapped,
            "parser_plants": parser_plants(records),
            "audit": audit_records(records)}


if __name__ == "__main__":
    out = extract_all()
    print(json.dumps({k: v for k, v in out.items()
                      if k not in ("mapped", "finite_helpers")}, indent=1))
    for m in out["mapped"]:
        print(m["index"], m.get("carrier_key"), m.get("check_name"),
              [(c["name"], c["file"], c["line"]) for c in m["cited_checks"]])

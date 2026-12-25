"""NullDDI step 27a v1.2 (NullDDI-revision issue #10): build, for every one-direction (N1) pair, the label
text a reader needs to say what is known about the UNDOCUMENTED direction (V -> P, where P -> V is the
documented null). Read from all openFDA labels of P and V (Drug Interactions, Clinical Pharmacology,
Pharmacokinetics, Mechanism of Action sections):
  both_named      sentences naming both drugs, other than the pair's own evidence sentences (up to 10)
  v_as_perp       sentences of V's labels on V as an inhibitor or inducer of enzymes or transporters,
                  in vitro or clinical (up to 6)
  p_disposition   sentences of P's labels on how P is metabolized or transported (up to 4)
Shortest distinct sentences first. Output: contexts.jsonl, one unit per pair, for step 27b.
"""
import argparse, csv, json, re, zipfile, hashlib
from collections import defaultdict
from pathlib import Path
import ijson

SECTIONS = ("drug_interactions", "clinical_pharmacology", "pharmacokinetics", "mechanism_of_action")
SPLIT = re.compile(r"(?<=[.;:])\s+(?=[A-Z0-9])")
ENZ = re.compile(r"\bcyp\s?\d|p-?gp|p-glycoprotein|\bugt|oatp|bcrp|\boat\d|\boct\d|\bmate|transporter", re.I)
PERP = re.compile(r"inhibit|induc", re.I)
DISP = re.compile(r"metaboli[sz]|substrate|eliminat|excret|clearance", re.I)


def clean(s):
    return re.sub(r"\s+", " ", s).strip()


def dedupe(xs, k):
    """Shortest first; drop near-duplicates (same words after removing case, hyphens and spacing)."""
    out, seen = [], set()
    for s in sorted(xs, key=len):
        key = re.sub(r"[^a-z0-9]", "", s.lower().replace("co-admin", "coadmin"))
        if key not in seen and not s.rstrip().endswith(":"):
            seen.add(key); out.append(s)
        if len(out) == k:
            break
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ("labels", "release", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    rel = Path(a.release)
    pairs = [r for r in csv.DictReader(open(rel / "nullddi_pairs.csv", encoding="utf-8")) if r["status"].startswith("N1")]
    names = set()
    for r in pairs:
        names |= {r["drug_a"].lower(), r["drug_b"].lower()}
    names = {n for n in names if not n.isdigit()}
    pats = {n: re.compile(r"\b" + re.escape(n) + r"\b", re.I) for n in names}
    first = defaultdict(set)
    for n in names:
        first[n.split()[0]].add(n)
    ev = defaultdict(set)
    sid = {}
    for r in csv.DictReader(open(rel / "nullddi_statements.csv", encoding="utf-8")):
        sid[r["statement_id"]] = frozenset((r["perpetrator"].lower(), r["victim"].lower()))
    for r in csv.DictReader(open(rel / "nullddi_evidence_sentences.csv", encoding="utf-8")):
        if r["statement_id"] in sid:
            ev[sid[r["statement_id"]]].add(clean(r["quote"]).lower()[:100])
    sents = defaultdict(set)          # drug name -> distinct sentences from its own labels
    for z in sorted(Path(a.labels).glob("drug-label-*.json.zip")):
        with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as fh:
            for lab in ijson.items(fh, "results.item"):
                o = lab.get("openfda") or {}
                subs = [s.lower() for s in o.get("substance_name", [])]
                own = {n for s in subs for w in set(re.findall(r"[a-z0-9-]+", s)) for n in first.get(w, ()) if pats[n].search(s)}
                if not own:
                    continue
                raw = " ".join(" ".join(lab.get(s, [])) for s in SECTIONS)
                for s in SPLIT.split(raw):
                    s = clean(s)
                    if 20 < len(s) < 700:
                        for n in own:
                            sents[n].add(s)
        print(z.name, flush=True)
    out = []
    for i, r in enumerate(pairs, 1):
        P, V = [x.strip() for x in r["documented"].split("->")]
        p, v = P.lower(), V.lower()
        if p not in pats or v not in pats:
            continue
        pool = sents[p] | sents[v]
        both = dedupe({s for s in pool if pats[p].search(s) and pats[v].search(s)
                       and not any(q in s.lower() for q in ev[frozenset((p, v))])}, 10)
        vperp = dedupe({s for s in sents[v] if PERP.search(s) and ENZ.search(s) and not pats[p].search(s)}, 6)
        pdisp = dedupe({s for s in sents[p] if DISP.search(s) and ENZ.search(s) and not pats[v].search(s)}, 4)
        out.append({"unit_id": f"r{i:04d}", "documented_perpetrator": P, "documented_victim": V,
                    "reverse_perpetrator": V, "reverse_victim": P, "reverse_fda": r["reverse_fda"],
                    "both_named": both, "v_as_perp": vperp, "p_disposition": pdisp})
    Path(a.out).mkdir(parents=True, exist_ok=True)
    with open(Path(a.out) / "contexts.jsonl", "w", encoding="utf-8") as f:
        for u in out:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    meta = {"script": "27a_reverse_context_v1_2.py", "version": "1.2.0", "units": len(out),
            "pairs_sha256": hashlib.sha256((rel / "nullddi_pairs.csv").read_bytes()).hexdigest(),
            "with_both_named": sum(1 for u in out if u["both_named"]),
            "with_v_as_perp": sum(1 for u in out if u["v_as_perp"]),
            "with_nothing": sum(1 for u in out if not (u["both_named"] or u["v_as_perp"] or u["p_disposition"]))}
    (Path(a.out) / "contexts_meta.json").write_text(json.dumps(meta, indent=1)); print(json.dumps(meta))


if __name__ == "__main__":
    main()

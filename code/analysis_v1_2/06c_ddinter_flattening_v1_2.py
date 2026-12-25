"""NullDDI step 6c v1.2 (NullDDI-revision issue #11): DDInter 2.0 listing of the released pairs,
stratified by what the documented negatives actually cover.

DDInter's download gives an undirected pair and a severity level, with no mechanism and no direction.
A listing therefore contradicts the documented negatives only if those negatives cover every way the
listed interaction could arise. With the information available, a listing is classed as:

  covered_both_directions_pk_and_pd  pair documented as non-interacting in both directions, and the
                                     documented statements together cover both PK and PD
                                     -> the only listings that can be read as conflicting with the labels
  pd_not_covered                     documented in both directions, PK only (a PD interaction is not excluded)
  reverse_not_documented             documented in one direction only (N1): the listing may refer to the
                                     other direction; split by the FDA-table class of that direction
  undirected_only                    only undirected statements (N0)

Everything except the first class is flattening: an undirected listing that does not record which
direction and dimension the labels documented. DDInter is CC BY-NC-SA: analysis only, no row is exported.
The download covers ATC codes A,B,D,H,L,P,R,V only, so listing counts are lower bounds.
"""
import argparse, csv, importlib.util, json, hashlib
from collections import Counter, defaultdict
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("tb", here / "05_tier_b_fda_tables.py")
tb = importlib.util.module_from_spec(spec); spec.loader.exec_module(tb)
RANK = {"Major": 3, "Moderate": 2, "Minor": 1, "Unknown": 0}

ap = argparse.ArgumentParser()
for k in ("ddinter", "rxnorm", "release", "out"):
    ap.add_argument("--" + k, required=True)
a = ap.parse_args()
ex, lex, _ = tb.load_lexicon(a.rxnorm)

dd, cache, dd_drugs = {}, {}, set()
for fp in sorted(Path(a.ddinter).glob("ddinter_downloads_code_*.csv")):
    with open(fp, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ids = []
            for n in (r["Drug_A"].strip().lower(), r["Drug_B"].strip().lower()):
                if n not in cache:
                    cache[n] = tb.to_in(n, ex, lex)[0]
                ids.append(cache[n])
            if None in ids or ids[0] == ids[1]:
                continue
            dd_drugs.update(ids)
            k = tuple(sorted(ids))
            if k not in dd or RANK.get(r["Level"], 0) > RANK.get(dd[k], 0):
                dd[k] = r["Level"]

rel = Path(a.release)
dims, dirs = defaultdict(set), defaultdict(set)
for r in csv.DictReader(open(rel / "nullddi_statements.csv", encoding="utf-8")):
    k = tuple(sorted((r["perpetrator_rxcui"], r["victim_rxcui"])))
    d = r["dimension"]
    dims[k] |= {"PK", "PD"} if d == "PK+PD" else ({d} if d in ("PK", "PD") else {"not_stated"})
    if r["kind"] == "directional":
        dirs[k].add((r["perpetrator_rxcui"], r["victim_rxcui"]))

rows = []
for r in csv.DictReader(open(rel / "nullddi_pairs.csv", encoding="utf-8")):
    k = tuple(sorted((r["rxcui_a"], r["rxcui_b"])))
    st = r["status"]
    if st.startswith("N2"):
        cls = "covered_both_directions_pk_and_pd" if {"PK", "PD"} <= dims[k] else "pd_not_covered"
    elif st.startswith("N1"):
        cls = "reverse_not_documented__" + (r["reverse_fda"] or "missing")
    else:
        cls = "undirected_only"
    rows.append({"pair": k, "status": st[:2], "class": cls, "dims": "+".join(sorted(dims[k])),
                 "in_ddinter": k[0] in dd_drugs and k[1] in dd_drugs, "level": dd.get(k)})

def tab(sel):
    out = {}
    for c in sorted({x["class"] for x in sel}):
        s = [x for x in sel if x["class"] == c]
        b = [x for x in s if x["in_ddinter"]]
        l = [x for x in b if x["level"]]
        out[c] = {"pairs": len(s), "both_drugs_in_ddinter": len(b), "listed": len(l),
                  "listed_share": round(len(l) / len(b), 4) if b else None,
                  "levels": dict(Counter(x["level"] for x in l))}
    return out

base = [x for x in rows if x["in_ddinter"]]
listed = [x for x in base if x["level"]]
out = {"script": "06c_ddinter_flattening_v1_2.py", "version": "1.2.0",
       "input_sha256": {n: hashlib.sha256((rel / n).read_bytes()).hexdigest() for n in ("nullddi_pairs.csv", "nullddi_statements.csv")},
       "ddinter_pairs_mapped": len(dd),
       "overall": {"pairs": len(rows), "both_drugs_in_ddinter": len(base), "listed": len(listed),
                   "listed_share": round(len(listed) / len(base), 4)},
       "by_status": {s: {"both_drugs_in_ddinter": sum(1 for x in base if x["status"] == s),
                         "listed": sum(1 for x in listed if x["status"] == s)} for s in ("N2", "N1", "N0")},
       "by_class": tab(rows),
       "listed_by_documented_dimension": dict(Counter(x["dims"] for x in listed)),
       "listings_conflicting_with_labels": sum(1 for x in listed if x["class"] == "covered_both_directions_pk_and_pd"),
       "listings_flattening": sum(1 for x in listed if x["class"] != "covered_both_directions_pk_and_pd")}
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
Path(a.out).write_text(json.dumps(out, indent=1))
print(json.dumps({k: out[k] for k in ("overall", "by_status", "by_class", "listed_by_documented_dimension",
                                      "listings_conflicting_with_labels", "listings_flattening")}, indent=1))

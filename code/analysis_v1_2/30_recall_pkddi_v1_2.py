"""NullDDI step 30 v1.2 (issue #3): recall against an independent, manually built reference.

Shugg et al. 2026 publish no pair list, so recall is estimated against PK-DDI DB (Jang et al., npj Digit Med
2022; github harryscpt/pk-ddip), built by ten curators from FDA labels on DailyMed (May 2020): perpetrator
(d1), victim (d2), AUC fold change. Used for analysis only; not redistributed.

Reference rows (directional, perpetrator -> victim), both drugs mapped DrugBank -> RxNorm ingredient through
Wikidata (P715 x P3345):
  R_text   AUC FC exactly 1.00: the curators' code for a label that states no effect without a number
           (the statement type NullDDI targets)
  R_band   AUC FC within 0.80-1.25 (Jang's negative definition; includes numeric equivalence results)
In scope (two definitions): a current openFDA label of either drug (Drug Interactions, Clinical Pharmacology or
Pharmacokinetics sections) still has a sentence naming both drugs (named_together), or such a sentence that also
carries a broad negation cue, wider than the extractor's lexicon (named_with_negation; the stricter scope, because
some reference rows coded 1.00 rest on recommendations or pharmacodynamic text).
Recall: share of in-scope reference rows for which NullDDI holds a statement for the same pair in the same
direction (directional recall) or in either direction (pair recall). Misses are listed with the label sentence
that names both drugs, for reading.

Usage: python 30_recall_pkddi_v1_2.py --pkddi "PK-DDI DB.xlsx" --wikidata wikidata_drugbank_rxnorm_20261120.json
         --rxnorm rxnorm_ingredients_IN_PIN_MIN_20261117.json --statements nullddi_statements.csv
         --labels data/raw/openfda_label --out results/v1_2_analyses/recall_pkddi
"""
import argparse, csv, json, math, re, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import ijson
import pandas as pd

SECTIONS = ("drug_interactions", "clinical_pharmacology", "pharmacokinetics")
SPLIT = re.compile(r"(?<=[.;:])\s+(?=[A-Z0-9])")
# broad negation cue (wider than the extractor lexicon): used only to define the strict scope
BROADNEG = re.compile(r"\bno (?:clinically |statistically )?(?:significant |relevant |meaningful |important |apparent |notable )?"
                      r"(?:effect|effects|change|changes|interaction|interactions|influence|impact|alteration|difference)|"
                      r"\b(?:did|does|do|was|were) not (?:\w+ ){0,3}(?:alter|affect|change|influence|increase|decrease|modify|altered|affected|changed)|"
                      r"\bunaffected\b|\bunchanged\b|\bnot (?:significantly )?(?:altered|affected|changed)\b|\bwithout (?:any )?(?:effect|change)", re.I)


def wilson(k, n, z=1.96):
    if not n:
        return [None, None]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * (c - h), 1), round(100 * (c + h), 1)]


def main():
    ap = argparse.ArgumentParser()
    for k in ("pkddi", "wikidata", "rxnorm", "statements", "labels", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    db2rx = defaultdict(set)
    for dbid, rx in json.load(open(a.wikidata, encoding="utf-8"))["rows"]:
        db2rx[dbid].add(rx)
    ins = {c["rxcui"]: c["name"].lower() for c in json.load(open(a.rxnorm, encoding="utf-8"))["concepts"] if c["tty"] == "IN"}
    x = pd.read_excel(a.pkddi)
    rows, unm = [], 0
    for d1, d2, fc in zip(x.d1Code, x.d2Code, x["AUC FC"]):
        p = sorted(r for r in db2rx.get(d1, ()) if r in ins); v = sorted(r for r in db2rx.get(d2, ()) if r in ins)
        if len(p) != 1 or len(v) != 1 or p[0] == v[0]:
            unm += 1; continue
        rows.append({"p": p[0], "v": v[0], "fc": float(fc)})
    ref = [r for r in rows if 0.8 <= r["fc"] <= 1.25]
    for r in ref:
        r["text"] = abs(r["fc"] - 1.0) < 1e-9
    # NullDDI statements
    dirn, pair = set(), set()
    for r in csv.DictReader(open(a.statements, encoding="utf-8")):
        if r["kind"] == "directional":
            dirn.add((r["perpetrator_rxcui"], r["victim_rxcui"]))
        pair.add(frozenset((r["perpetrator_rxcui"], r["victim_rxcui"])))
    # scope: current labels still name both drugs in one sentence
    names = {rx: ins[rx] for r in ref for rx in (r["p"], r["v"])}
    pats = {rx: re.compile(r"\b" + re.escape(n) + r"\b") for rx, n in names.items()}
    partners = defaultdict(set)
    for r in ref:
        partners[r["p"]].add(r["v"]); partners[r["v"]].add(r["p"])
    seen, negseen = {}, {}
    for z in sorted(Path(a.labels).glob("drug-label-*.json.zip")):
        with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as fh:
            for lab in ijson.items(fh, "results.item"):
                o = lab.get("openfda") or {}
                subs = " ".join(o.get("substance_name", []) + o.get("generic_name", [])).lower()
                own = [rx for rx in partners if pats[rx].search(subs)]
                if not own:
                    continue
                raw = " ".join(" ".join(lab.get(s, [])) for s in SECTIONS); low = raw.lower(); sents = None
                for rx in own:
                    for m in partners[rx]:
                        k = frozenset((rx, m))
                        if k in negseen or not pats[m].search(low):
                            continue
                        if sents is None:
                            sents = [s.lower() for s in SPLIT.split(raw)]
                        for s in sents:
                            if pats[m].search(s) and pats[rx].search(s):
                                t = re.sub(r"\s+", " ", s)[:400]
                                seen.setdefault(k, t)
                                if BROADNEG.search(s):
                                    negseen[k] = t; break
        print(z.name, len(seen), flush=True)
    rep = {"pkddi_rows": int(len(x)), "rows_mapped": len(rows), "rows_unmapped": unm, "reference_rows_0.80_1.25": len(ref)}
    misses = []
    for lab, sub in (("R_text", [r for r in ref if r["text"]]), ("R_band", ref)):
        seenkeys = {}
        for r in sub:                          # one row per direction
            seenkeys[(r["p"], r["v"])] = r
        sub = list(seenkeys.values())
        rep[lab] = {"directional_rows": len(sub)}
        for sc, keyset in (("named_together", seen), ("named_with_negation", negseen)):
            scope = [r for r in sub if frozenset((r["p"], r["v"])) in keyset]
            kd = sum((r["p"], r["v"]) in dirn for r in scope); kp = sum(frozenset((r["p"], r["v"])) in pair for r in scope)
            rep[lab][sc] = {"in_scope": len(scope), "found_directional": kd, "found_pair": kp,
                            "directional_recall_pct": round(100 * kd / len(scope), 1) if scope else None, "directional_ci": wilson(kd, len(scope)),
                            "pair_recall_pct": round(100 * kp / len(scope), 1) if scope else None, "pair_ci": wilson(kp, len(scope))}
            if lab == "R_text" and sc == "named_with_negation":
                misses = [{"perpetrator": names[r["p"]], "victim": names[r["v"]], "auc_fc": r["fc"],
                           "label_sentence": keyset[frozenset((r["p"], r["v"]))]} for r in scope if (r["p"], r["v"]) not in dirn]
    (out / "recall_pkddi_v1_2.json").write_text(json.dumps(rep, indent=1))
    with open(out / "recall_misses_R_text.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["perpetrator", "victim", "auc_fc", "label_sentence"]); w.writeheader(); w.writerows(misses)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()

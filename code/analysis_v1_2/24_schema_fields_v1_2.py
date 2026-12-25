"""NullDDI step 24 v1.2 (NullDDI-revision issue #9): measured analyte, evidence type and food state
for every released statement, read from its evidence sentences with fixed text rules.

These are rule-based labels (an "extractor A" for the new fields). They are not validated: the
pharmacist review (issue #2) records analyte and evidence type independently, and these labels will be
scored against the adjudicated judgments under the rules pre-specified in #2. Nothing here changes the
frozen release; the output is a separate table keyed by statement_id.

Per sentence:
  food_state     fed | fasted | fed_and_fasted | not_stated
  evidence       set of: clinical_study, population_pk, pbpk_model, in_vitro  (empty = not_stated)
  analyte        combined (one combined measure of parent and metabolite) | metabolite_named |
                 other_endpoint (INR, QTc, ...) | parent_implied (no analyte other than the drug named)
Per statement: union over its sentences; evidence_type_main = the strongest type present, in the order
clinical_study > population_pk > pbpk_model > in_vitro > design_not_stated (a result with no study design named in the sentence).
"""
import argparse, csv, json, re, hashlib
from collections import Counter, defaultdict
from pathlib import Path

FED = re.compile(r"\b(fed (state|conditions?)|with (a )?(high[- ]fat |high[- ]calorie |low[- ]fat |standard |light )?(meal|food|breakfast)|high[- ]fat (meal|breakfast)|after (a )?meal|postprandial)\b")
FASTED = re.compile(r"\b(fasted|fasting (state|conditions?)|under fasting|empty stomach)\b")
PBPK = re.compile(r"\bpbpk\b|physiologically[- ]based pharmacokinetic|\bmodel(?:l?ing|l?ed)?\b[^.]{0,40}\b(predict|simulat)|\bsimulat(ed|ions?)\b|\bpredicted (to|that)\b")
POPPK = re.compile(r"population (pharmacokinetic|pk)|\bpop[- ]?pk\b|cross[- ]study comparison")
INVITRO = re.compile(r"\bin vitro\b|human liver microsom|hepatocytes|recombinant (cyp|human)")
CLIN = re.compile(r"clinical (drug[- ]drug |drug[- ])?(interaction )?(stud|trial)|drug[- ]interaction (stud|trial)|healthy (volunteers?|subjects?|adults?|participants?)|\bin (adult |pediatric )?(patients|subjects|volunteers)\b|were observed when|was (co-?administered|coadministered)|(co-?administration|coadministration) of|when (used|given|administered|co-?administered|coadministered) (concomitantly |together )?with|(single|multiple|repeated)[- ]dose|steady[- ]state|\b\d+(\.\d+)? ?(mg|mcg|g)\b")
COMBINED = re.compile(r"combined (exposure|auc|cmax|concentrations?|pharmacokinetics)|\bplus m\d+\b|plus (its )?(active |major )?metabolites?|total active moiety|(parent|drug) (plus|and) (its )?(active |major )?metabolites? (combined|together)|sum of [^.]{0,40}metabolite")
METAB = re.compile(r"\b(active |major |main |circulating )?metabolites?\b|\bm\d{1,2}\b|\bdesmethyl|\bn-desalkyl|\bhydroxy-?[a-z]{3,}")
OTHER = re.compile(r"\binr\b|\bqtc?\b|prothrombin|blood pressure|heart rate|blood glucose|platelet aggregation|bleeding time|sedation|psychomotor")
ORDER = ("clinical_study", "population_pk", "pbpk_model", "in_vitro")


def classify(sentence):
    s = sentence.lower()
    fed, fasted = bool(FED.search(s)), bool(FASTED.search(s))
    food = "fed_and_fasted" if fed and fasted else "fed" if fed else "fasted" if fasted else "not_stated"
    ev = set()
    if PBPK.search(s): ev.add("pbpk_model")
    if POPPK.search(s): ev.add("population_pk")
    if INVITRO.search(s): ev.add("in_vitro")
    if CLIN.search(s): ev.add("clinical_study")
    if COMBINED.search(s): an = "combined"
    elif OTHER.search(s): an = "other_endpoint"
    elif METAB.search(s): an = "metabolite_named"
    else: an = "parent_implied"
    return food, ev, an


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rel = Path(a.release)
    st = {r["statement_id"]: r for r in csv.DictReader(open(rel / "nullddi_statements.csv", encoding="utf-8"))}
    agg = defaultdict(lambda: {"food": set(), "ev": set(), "an": set(), "n": 0, "seen": set()})
    for r in csv.DictReader(open(rel / "nullddi_evidence_sentences.csv", encoding="utf-8")):
        key = (r["sentence"], r["set_id"])
        g = agg[r["statement_id"]]
        if key in g["seen"]:
            continue                      # same sentence listed under two sections
        g["seen"].add(key); g["n"] += 1
        f, e, an = classify(r["sentence"])
        g["food"].add(f); g["ev"] |= e; g["an"].add(an)
    rows = []
    for sid, r in st.items():
        g = agg.get(sid)
        if not g:
            continue
        food = sorted(g["food"] - {"not_stated"}) or ["not_stated"]
        main_ev = next((t for t in ORDER if t in g["ev"]), "design_not_stated")
        an = g["an"]
        analyte = ("combined" if "combined" in an else "other_endpoint" if "other_endpoint" in an
                   else "metabolite_named" if "metabolite_named" in an else "parent_implied")
        rows.append({"statement_id": sid, "kind": r["kind"], "perpetrator": r["perpetrator"], "victim": r["victim"],
                     "dimension": r["dimension"], "n_sentences_read": g["n"], "food_state": "+".join(food),
                     "evidence_types": "+".join(t for t in ORDER if t in g["ev"]) or "design_not_stated",
                     "evidence_type_main": main_ev, "analyte": analyte})
    Path(a.out).mkdir(parents=True, exist_ok=True)
    with open(Path(a.out) / "nullddi_schema_fields_v1_2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    d = [x for x in rows if x["kind"] == "directional"]
    summ = {"script": "24_schema_fields_v1_2.py", "version": "1.2.0",
            "input_sha256": {n: hashlib.sha256((rel / n).read_bytes()).hexdigest() for n in ("nullddi_statements.csv", "nullddi_evidence_sentences.csv")},
            "statements": len(rows), "directional": len(d),
            "directional_by_evidence_type_main": dict(Counter(x["evidence_type_main"] for x in d)),
            "directional_without_clinical_study": sum(1 for x in d if x["evidence_type_main"] != "clinical_study"),
            "directional_by_analyte": dict(Counter(x["analyte"] for x in d)),
            "directional_by_food_state": dict(Counter(x["food_state"] for x in d)),
            "combined_measure_statements": [f'{x["statement_id"]} {x["perpetrator"]} -> {x["victim"]}' for x in d if x["analyte"] == "combined"]}
    (Path(a.out) / "schema_fields_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()

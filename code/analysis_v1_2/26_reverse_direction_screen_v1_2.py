"""NullDDI step 26 v1.2 (NullDDI-revision issue #10): screen both drugs' labels for any mention of the
undocumented direction of the 760 one-direction (N1) pairs.

For each N1 pair (P -> V documented as non-interacting), every sentence in the Drug Interactions, Clinical
Pharmacology and Pharmacokinetics sections of every openFDA label of P or V that names both drugs is
collected, except sentences already used as evidence for the pair's statements (same sentence, or containing one of
its evidence quotes). A pair is then:
  reverse_text_found      at least one such sentence: the labels say something more about the pair
                          (it may be the reverse direction, a PD effect or a recommendation); listed for review
  reverse_change_stated   one such sentence reports an exposure change of the documented victim's partner, i.e. a
                          candidate interaction in the undocumented direction (e.g. bexarotene halving atorvastatin
                          AUC, against the documented null for atorvastatin on bexarotene); for review
  no_other_mention        no such sentence: within the labels, the reverse direction is not documented
Combined with the FDA-table class of the reverse direction (release field reverse_fda: path_expected,
path_possible, no_path, undetermined), this gives the directional evidence matrix for #10.
This is a text screen, not a judgment: what each sentence says about direction is left to review.
"""
import argparse, csv, json, re, zipfile, hashlib
from collections import Counter, defaultdict
from pathlib import Path
import ijson

SECTIONS = ("drug_interactions", "clinical_pharmacology", "pharmacokinetics")
SPLIT = re.compile(r"(?<=[.;:])\s+(?=[A-Z0-9])")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", required=True)
    ap.add_argument("--release", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rel = Path(a.release)
    pairs = [r for r in csv.DictReader(open(rel / "nullddi_pairs.csv", encoding="utf-8")) if r["status"].startswith("N1")]
    name = {}
    for r in pairs:
        name[r["rxcui_a"]] = r["drug_a"].lower(); name[r["rxcui_b"]] = r["drug_b"].lower()
    byname = defaultdict(set)
    for r in pairs:
        byname[r["drug_a"].lower()].add(r["drug_b"].lower()); byname[r["drug_b"].lower()].add(r["drug_a"].lower())
    used, quotes = defaultdict(set), defaultdict(set)
    sid_pair = {}
    for r in csv.DictReader(open(rel / "nullddi_statements.csv", encoding="utf-8")):
        sid_pair[r["statement_id"]] = frozenset((r["perpetrator"].lower(), r["victim"].lower()))
    for r in csv.DictReader(open(rel / "nullddi_evidence_sentences.csv", encoding="utf-8")):
        if r["statement_id"] in sid_pair:
            used[sid_pair[r["statement_id"]]].add(re.sub(r"\s+", " ", r["sentence"].lower()).strip())
            quotes[sid_pair[r["statement_id"]]].add(re.sub(r"\s+", " ", r["quote"].lower()).strip()[:120])
    pats = {n: re.compile(r"\b" + re.escape(n) + r"\b") for n in byname if not n.isdigit()}
    found = defaultdict(set)
    for z in sorted(Path(a.labels).glob("drug-label-*.json.zip")):
        with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as fh:
            for lab in ijson.items(fh, "results.item"):
                o = lab.get("openfda") or {}
                subs = " ".join(o.get("substance_name", []) + o.get("generic_name", [])).lower()
                own = [n for n in pats if pats[n].search(subs)]
                if not own:
                    continue
                raw = " ".join(" ".join(lab.get(s, [])) for s in SECTIONS)
                text = raw.lower()
                sents = None
                for n in own:
                    for m in byname[n]:
                        if m in pats and pats[m].search(text):
                            if sents is None:   # split on the original case, then compare in lower case
                                sents = [x.lower() for x in SPLIT.split(raw)]
                            for sent in sents:
                                if pats[m].search(sent) and pats[n].search(sent):
                                    s = re.sub(r"\s+", " ", sent).strip()
                                    k = frozenset((n, m))
                                    if s not in used[k] and not any(q in s for q in quotes[k]) and len(s) < 1500:
                                        found[frozenset((n, m))].add(s[:600])
        print(z.name, len(found), flush=True)
    rows, mat = [], Counter()
    CHANGE = re.compile(r"increase|decrease|reduc|elevat|lower|higher|\d+(\.\d+)? ?(%|-fold|fold)|\binhibit|\binduc")
    NULL = re.compile(r"\bno (clinically )?(significant|relevant|meaningful|important)|did not|does not|not (significantly )?(alter|affect|change|influence)|no (effect|change|interaction)")
    for r in pairs:
        k = frozenset((r["drug_a"].lower(), r["drug_b"].lower()))
        P, V = [x.strip().lower() for x in r["documented"].split("->")] if "->" in r["documented"] else (None, None)
        rev_change = []
        for s_ in found.get(k, ()):
            if P and CHANGE.search(s_) and not NULL.search(s_) and re.search(r"(exposure|auc|cmax|concentration|level|clearance)s?[^.]{0,40}\b" + re.escape(P) + r"\b|\b" + re.escape(P) + r"\b[^.]{0,25}(exposure|auc|cmax|concentration|level|clearance)", s_):
                rev_change.append(s_)
        cls = ("reverse_change_stated" if rev_change else "reverse_text_found") if found.get(k) else "no_other_mention"
        if rev_change:
            found[k] = set(rev_change)
        mat[(r["reverse_fda"] or "missing", cls)] += 1
        rows.append({"drug_a": r["drug_a"], "drug_b": r["drug_b"], "documented": r["documented"],
                     "reverse_fda": r["reverse_fda"], "label_screen": cls, "n_other_sentences": len(found.get(k, ())),
                     "example_sentence": sorted(found.get(k, [""]), key=len)[0][:400]})
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with open(out / "reverse_direction_screen_v1_2.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    summ = {"script": "26_reverse_direction_screen_v1_2.py", "version": "1.2.0",
            "pairs_sha256": hashlib.sha256((rel / "nullddi_pairs.csv").read_bytes()).hexdigest(),
            "n1_pairs": len(pairs), "by_label_screen": dict(Counter(r["label_screen"] for r in rows)),
            "matrix_reverse_fda_x_label_screen": {f"{a}|{b}": n for (a, b), n in sorted(mat.items())}}
    (out / "reverse_direction_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()

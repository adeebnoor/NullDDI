"""NullDDI step 25a v1.2 (issue #4): facts from all openFDA labels about the ingredients that carry a
model-flagged strong restriction, used by step 25b to apply the 'normal use' rule.

For every label whose openfda.substance_name / generic_name contains a target ingredient, records:
routes (openfda.route), brand names, whether the label is single-ingredient, product dosage forms
(from spl_product_data_elements; unreliable, not used) and the dosage forms named in the Dosage Forms and Strengths section (dfs_text) and whether the Dosage and Administration section describes on-demand
or single-dose use. Streams the 14 bulk files; nothing is written back to the release.
"""
import argparse, json, re, zipfile
from collections import defaultdict
from pathlib import Path
import ijson

DILUENT = re.compile(r"sodium chloride|water|dextrose|citric acid|sodium citrate|saline|mannitol")
FORMS = ["delayed release", "extended release", "immediate release", "orally disintegrating", "chewable",
         "film coated", "tablet", "capsule", "solution", "suspension", "injection", "injectable", "powder",
         "spray", "patch", "film", "gel", "cream", "ointment", "lotion", "suppository", "aerosol", "inhalant",
         "granule", "syrup", "elixir", "lozenge", "implant", "ring", "insert", "emulsion", "kit"]
VARIANTS = {"immediate release": r"immediate[- ]release", "extended release": r"extended[- ]release|\b(xr|er)\b",
            "delayed release": r"delayed[- ]release|\bdr\b", "sustained release": r"sustained[- ]release|\bsr\b",
            "orally disintegrating": r"orally disintegrating|\bodt\b", "oral solution": r"oral solution",
            "suspension": r"suspension", "slow release": r"slow[- ]release|long[- ]acting", "nasal spray": r"nasal spray|intranasal", "transdermal": r"transdermal|\bpatch",
            "injection": r"injection|intravenous|for infusion", "tablet": r"\btablets?\b", "capsule": r"\bcapsules?\b"}
ONDEMAND = re.compile(r"(prior to|before) sexual activity|at the onset of (a |the )?(migraine|headache|symptoms|seizure)|"
                      r"one-time (oral )?dose|"
                      r"treatment (consists|is) (of )?a single dose")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", required=True)
    ap.add_argument("--targets", required=True, help="json list of lower-case ingredient names")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    targets = set(json.load(open(a.targets)))
    facts = defaultdict(lambda: {"labels": 0, "single_ingredient_labels": 0, "routes": defaultdict(int),
                                 "brands": set(), "forms_single": defaultdict(int), "combo_partners": defaultdict(int),
                                 "ondemand_labels": 0, "dfs_text": defaultdict(int), "dfs_labels": 0,
                                 "brand_facts": defaultdict(lambda: {"labels": 0, "single": 0, "routes": defaultdict(int), "dfs_text": defaultdict(int), "dfs_labels": 0})})
    for z in sorted(Path(a.labels).glob("drug-label-*.json.zip")):
        with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as fh:
            for lab in ijson.items(fh, "results.item"):
                o = lab.get("openfda") or {}
                subs = [s.lower() for s in o.get("substance_name", [])]
                gen = " ".join(o.get("generic_name", [])).lower()
                hits = {t for t in targets if t in subs or re.search(r"\b" + re.escape(t) + r"\b", gen)}
                if not hits:
                    continue
                actives = {x for x in subs if not DILUENT.search(x)}
                single = len(actives) <= 1
                pde = " ".join(lab.get("spl_product_data_elements", [])).lower()[:600]
                da = " ".join(lab.get("dosage_and_administration", [])).lower()[:4000]
                forms = {f for f in FORMS if f in pde.replace("-", " ").replace(",", " ")}
                dfs = " ".join(lab.get("dosage_forms_and_strengths", [])).lower()[:3000]
                dvar = {v for v in VARIANTS if dfs and re.search(VARIANTS[v], dfs)}
                for t in hits:
                    f = facts[t]
                    f["labels"] += 1
                    for b in {b.lower() for b in o.get("brand_name", [])}:
                        bf = f["brand_facts"][b]
                        bf["labels"] += 1; bf["single"] += int(single)
                        for r in o.get("route", []):
                            bf["routes"][r.lower()] += 1
                        if dfs:
                            bf["dfs_labels"] += 1
                            for v in dvar:
                                bf["dfs_text"][v] += 1
                    for r in o.get("route", []):
                        f["routes"][r.lower()] += 1
                    f["brands"].update(b.lower() for b in o.get("brand_name", []))
                    if single:
                        f["single_ingredient_labels"] += 1
                        for fm in forms:
                            f["forms_single"][fm] += 1
                        if ONDEMAND.search(da):
                            f["ondemand_labels"] += 1
                        if dfs:
                            f["dfs_labels"] += 1
                            for v in dvar:
                                f["dfs_text"][v] += 1
                    else:
                        for s in actives - {t}:
                            f["combo_partners"][s] += 1
        print(z.name, len(facts), flush=True)
    conv = lambda v: sorted(v) if isinstance(v, set) else {k: conv(x) for k, x in v.items()} if isinstance(v, dict) else v
    out = {t: conv(dict(f)) for t, f in facts.items()}
    Path(a.out).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

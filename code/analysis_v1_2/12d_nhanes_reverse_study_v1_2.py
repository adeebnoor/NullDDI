"""NullDDI step 12d v1.2 (issue #10): residents using a one-direction pair, by what both drugs' labels
document about the other direction (step 27 classification), on the v1.2 'upper' usability rule
(strong restrictions kept unless the normal-use rule calls them normal use; review cases kept as restrictions).

Same NHANES definitions as step 12 (P_RXQ_RX + P_DEMO 2017-March 2020, 30-day use, two different products,
WTINTPRP weights, Taylor SE over SDMVSTRA/SDMVPSU, NCHS reliability: n >= 30 and RSE <= 30%).
Other-direction classes (a pair takes the class of its unit; units agree across two runs or are 'uncertain'):
  clinical_study_documented   interaction_documented or no_interaction_documented
  no_clinical_study           not_addressed, mechanism_suggests_possible, mechanism_suggests_unlikely
  uncertain                   runs disagree, missing, or the pair has no unit
"""
import argparse, csv, importlib.util, json, math
from collections import Counter, defaultdict
from pathlib import Path
import pandas as pd

ap = argparse.ArgumentParser()
for k in ("nhanes", "rxnorm", "pairs", "nulls", "condition", "normal_use", "contexts", "reverse", "tierb", "out"):
    ap.add_argument("--" + k, required=True)
ap.add_argument("--ddinter")     # v1.1: DDInter 2.0 download folder (analysis only, not redistributed)
a = ap.parse_args()
spec = importlib.util.spec_from_file_location("tb", a.tierb); tb = importlib.util.module_from_spec(spec); spec.loader.exec_module(tb)
ex, lex, _ = tb.load_lexicon(a.rxnorm)
N = Path(a.nhanes)
dm = pd.read_sas(N / "P_DEMO.xpt", format="xport", encoding="latin1")[["SEQN", "WTINTPRP", "SDMVSTRA", "SDMVPSU"]].set_index("SEQN")
rx = pd.read_sas(N / "P_RXQ_RX.xpt", format="xport", encoding="latin1"); rx = rx[rx.RXDUSE == 1]
cache, person, products = {}, defaultdict(set), defaultdict(list)
for seqn, drug in zip(rx.SEQN, rx.RXDDRUG.fillna("")):
    prod = set()
    for part in drug.split(";"):
        p = part.strip().lower()
        if not p or p.startswith("99999") or "unspecified" in p:
            continue
        if p not in cache:
            cache[p] = tb.to_in(p, ex, lex)[0]
        if cache[p]:
            person[seqn].add(cache[p]); prod.add(cache[p])
    if prod:
        products[seqn].append(prod)

pairs = {tuple(sorted((r["rxcui_a"], r["rxcui_b"]))): r for r in csv.DictReader(open(a.pairs, encoding="utf-8"))}
name2cui, rev_fda = {}, defaultdict(set)
for r in csv.DictReader(open(a.nulls, encoding="utf-8")):
    k = tuple(sorted((r["perpetrator_rxcui"], r["victim_rxcui"])))
    name2cui[(r["perpetrator"], r["victim"])] = k; rev_fda[k].add(r["reverse_fda"] or "-")
STRONG = {"single_dose_perpetrator", "victim_specific_product", "perpetrator_specific_product", "specific_route", "staggered_administration"}
normal = {(r["perpetrator"], r["victim"]) for r in csv.DictReader(open(a.normal_use, encoding="utf-8")) if r["decision"] == "normal_use"}
usable = defaultdict(bool)
for line in open(a.condition, encoding="utf-8"):
    x = json.loads(line)
    if x["kind"] != "directional":
        continue
    k = tuple(sorted((x["perpetrator_rxcui"], x["victim_rxcui"])))
    strong = x.get("condition_llm") == "conditional" and set(x.get("condition_types", [])) & STRONG
    usable[k] |= (not strong) or ((x["perpetrator"], x["victim"]) in normal)

ctx = {json.loads(l)["unit_id"]: json.loads(l) for l in open(a.contexts, encoding="utf-8")}
CLASS = {"interaction_documented": "clinical_study_documented", "no_interaction_documented": "clinical_study_documented",
         "not_addressed": "no_clinical_study", "mechanism_suggests_possible": "no_clinical_study",
         "mechanism_suggests_unlikely": "no_clinical_study"}
pair_cls, unmatched = {}, 0
for l in open(a.reverse, encoding="utf-8"):
    r = json.loads(l); u = ctx[r["unit_id"]]
    k = name2cui.get((u["documented_perpetrator"], u["documented_victim"]))
    if not k:
        unmatched += 1; continue
    pair_cls[k] = CLASS.get(r["reverse_status"], "uncertain")
def other(k):
    return pair_cls.get(k, "uncertain")
def fda(k):
    v = rev_fda.get(k, set())
    return "fda_path" if v & {"path_expected", "path_possible"} else ("fda_no_path" if "no_path" in v else "fda_undetermined")

dd, dcache = {}, {}
if a.ddinter:
    for fp in sorted(Path(a.ddinter).glob("ddinter_downloads_code_*.csv")):
        for r in csv.DictReader(open(fp, encoding="utf-8", newline="")):
            ids = []
            for n in (r["Drug_A"].strip().lower(), r["Drug_B"].strip().lower()):
                if n not in dcache:
                    dcache[n] = tb.to_in(n, ex, lex)[0]
                ids.append(dcache[n])
            if None in ids or ids[0] == ids[1]:
                continue
            lv = r["Level"].strip(); k = tuple(sorted(ids))
            order = {"Major": 3, "Moderate": 2, "Minor": 1, "Unknown": 0}
            if order.get(lv, 0) >= order.get(dd.get(k, ""), -1):
                dd[k] = lv
groups = ["N1_no_clinical_study_ddinter_listed", "N1_no_clinical_study_ddinter_major", "N1_no_clinical_study_ddinter_major_or_moderate",
          "unconditional_N1", "N1_fda_undetermined", "N1_clinical_study_documented", "N1_no_clinical_study", "N1_uncertain",
          "N1_fda_undetermined_and_no_clinical_study", "N1_fda_undetermined_and_clinical_study_documented"]
ind = {g: {} for g in groups}
pair_users = defaultdict(list)
for seqn in dm.index:
    s = sorted(person.get(seqn, ())); hit = Counter()
    for i in range(len(s)):
        for j in range(i + 1, len(s)):
            k = (s[i], s[j])
            if k not in pairs or not pairs[k]["status"].startswith("N1") or not usable[k]:
                continue
            if not any(s[i] in p1 and s[j] in p2 and p1 is not p2 for p1 in products[seqn] for p2 in products[seqn]):
                continue
            hit["unconditional_N1"] = 1; c = other(k); hit["N1_" + c] = 1
            if c == "no_clinical_study" and k in dd:
                hit["N1_no_clinical_study_ddinter_listed"] = 1
                if dd[k] == "Major":
                    hit["N1_no_clinical_study_ddinter_major"] = 1
                if dd[k] in ("Major", "Moderate"):
                    hit["N1_no_clinical_study_ddinter_major_or_moderate"] = 1
                pair_users[k].append(seqn)
            elif c == "no_clinical_study":
                pair_users[k].append(seqn)
            if fda(k) == "fda_undetermined":
                hit["N1_fda_undetermined"] = 1
                if c in ("no_clinical_study", "clinical_study_documented"):
                    hit[f"N1_fda_undetermined_and_{c}"] = 1
    for g in groups:
        ind[g][seqn] = hit[g]
w, st, psu = dm.WTINTPRP, dm.SDMVSTRA, dm.SDMVPSU
def total(z):
    z = pd.Series(z).reindex(dm.index).fillna(0) * w; v = 0.0
    for h, sub in pd.DataFrame({"z": z, "h": st, "p": psu}).groupby("h"):
        c = sub.groupby("p").z.sum(); n = len(c)
        if n > 1:
            v += n / (n - 1) * ((c - c.mean()) ** 2).sum()
    return z.sum(), math.sqrt(v)
res = {}
for g in groups:
    t, se = total(ind[g]); n = int(sum(ind[g].values()))
    res[g] = {"n_participants": n, "weighted_millions": round(t / 1e6, 3), "se_millions": round(se / 1e6, 3),
              "rse_pct": round(100 * se / t, 1) if t else None, "reliable": bool(n >= 30 and t and se / t <= 0.30)}
n1 = [k for k, r in pairs.items() if r["status"].startswith("N1")]
lexname = {c["rxcui"]: c["name"] for c in json.load(open(next(Path(a.rxnorm).glob("rxnorm_ingredients_*.json")), encoding="utf-8"))["concepts"]}
top = []
for k, users in pair_users.items():
    t, se = total({u: 1 for u in users}); r = pairs[k]
    nm = lambda x, c: x if x and not x.isdigit() else lexname.get(c, c)
    top.append({"pair": f"{nm(r['drug_a'], r['rxcui_a'])} + {nm(r['drug_b'], r['rxcui_b'])}", "documented": r["documented"],
                "ddinter_level": dd.get(k, ""), "n_participants": len(set(users)), "weighted_thousands": float(round(t / 1e3, 1)),
                "rse_pct": float(round(100 * se / t, 1)), "reliable": bool(len(set(users)) >= 30 and se / t <= 0.30)})
top.sort(key=lambda x: -x["weighted_thousands"])
out = {"script": "12d_nhanes_reverse_study_v1_2.py", "pairs_N1": len(n1), "N1_pairs_by_other_direction": dict(Counter(other(k) for k in n1)),
       "N1_pairs_by_fda_x_other": dict(Counter(f"{fda(k)}|{other(k)}" for k in n1)), "units_unmatched": unmatched, "groups": res,
       "N1_no_clinical_study_pairs_used": len(pair_users),
       "N1_no_clinical_study_pairs_used_by_ddinter_level": dict(Counter(dd.get(k, "not listed") for k in pair_users)),
       "top_pairs_no_clinical_study": top[:25]}
Path(a.out).write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))

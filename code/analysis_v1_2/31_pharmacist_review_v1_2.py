"""NullDDI step 31 v1.2 (issues #2, #4): pharmacist review of a stratified random sample of 200 statements.

Reads the three review sheets (kept private, off main: they identify the reviewers), the frozen release
statements (stratum = restriction_strong; symmetric_phrasing_only) and the normal-use decisions (step 25b).
Writes per-reviewer counts, agreement (raw, Cohen's kappa with 'uncertain' as a category and excluded), the
final values (agreed values, or the third pharmacist's decision where the two differed), stratum-weighted
corpus estimates (150 strong restrictions and 882 others of 1,032), and agreement of the normal-use rule with
the final values on the sampled strong restrictions.

usage: 31_pharmacist_review_v1_2.py --a A.xlsx --b B.xlsx --adj ADJ.xlsx --statements nullddi_statements.csv
                                    --decisions normal_use_decisions_v1_2.csv --out pharmacist_review_v1_2.json
"""
import argparse, csv, json, math
from collections import Counter
import openpyxl

ap = argparse.ArgumentParser()
for k in ("a", "b", "adj", "statements", "decisions", "out"):
    ap.add_argument("--" + k, required=True)
a = ap.parse_args()
DIR, MAT = "reviewed_direction_correct_yes_no_uncertain", "reviewed_material_condition_yes_no_uncertain"
norm = lambda v: str(v).strip().lower()

ws = openpyxl.load_workbook(a.a)["Review"]; h = [c.value for c in ws[1]]
A = {r[h.index("statement_id")]: (norm(r[h.index(DIR)]), norm(r[h.index(MAT)]))
     for r in ws.iter_rows(min_row=2, values_only=True) if r[h.index("statement_id")]}
ws = openpyxl.load_workbook(a.b)["Review"]; h = [c.value for c in ws[1]]
B = {r[0]: (norm(r[h.index("direction_correct (yes/no/uncertain)")]), norm(r[h.index("material_condition (yes/no/uncertain)")]))
     for r in ws.iter_rows(min_row=2, values_only=True) if r[0]}
ws = openpyxl.load_workbook(a.adj)["Adjudication"]; h = [c.value for c in ws[1]]
J = {r[0]: (norm(r[13]), norm(r[14])) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]}
assert set(A) == set(B) and len(A) == 200
assert set(J) == {i for i in A if A[i] != B[i]}, "adjudication sheet must cover exactly the disagreements"
F = {i: (J[i] if A[i] != B[i] else A[i]) for i in A}

S = {r["statement_id"]: r for r in csv.DictReader(open(a.statements, encoding="utf-8"))}
yes = lambda v: str(v).lower() in ("true", "1", "yes")
strong = {i for i in A if yes(S[i]["restriction_strong"])}
sym = {i for i in A if yes(S[i]["symmetric_phrasing_only"])}
N_STRONG, N_ALL = 150, 1032
W = {"strong": N_STRONG / N_ALL, "other": (N_ALL - N_STRONG) / N_ALL}
STRATA = {"strong": [i for i in A if i in strong], "other": [i for i in A if i not in strong]}


def wilson(x, n, z=1.96):
    p = x / n; d = 1 + z * z / n; c = p + z * z / (2 * n); m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * (c - m) / d, 1), round(100 * (c + m) / d, 1)]


def weighted(vals, ids_by_stratum, value="yes"):
    out = {}
    for s, ids in ids_by_stratum.items():
        x = sum(vals[i] == value for i in ids)
        out[s] = {"x": x, "n": len(ids), "pct": round(100 * x / len(ids), 1), "wilson95": wilson(x, len(ids))}
    p = sum(W[s] * out[s]["x"] / out[s]["n"] for s in out)
    se = math.sqrt(sum(W[s] ** 2 * (q := out[s]["x"] / out[s]["n"]) * (1 - q) / out[s]["n"] for s in out))
    out["weighted_pct"] = round(100 * p, 1); out["weighted95"] = [round(100 * (p - 1.96 * se), 1), round(100 * (p + 1.96 * se), 1)]
    return out


def kappa(pairs):
    n = len(pairs); po = sum(x == y for x, y in pairs) / n
    ca, cb = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / n / n
    return {"n": n, "agree": sum(x == y for x, y in pairs), "raw_pct": round(100 * po, 1),
            "kappa": round((po - pe) / (1 - pe), 2) if pe < 1 else None}


res = {"script": "31_pharmacist_review_v1_2.py", "sample": 200, "strata": {s: len(v) for s, v in STRATA.items()},
       "disagreements_adjudicated": len(J)}
for k, name in ((0, "direction_correct"), (1, "material_condition")):
    pairs = [(A[i][k], B[i][k]) for i in A]
    res[name] = {
        "reviewer_A": weighted({i: A[i][k] for i in A}, STRATA),
        "reviewer_B": weighted({i: B[i][k] for i in A}, STRATA),
        "agreement_uncertain_as_category": kappa(pairs),
        "agreement_uncertain_excluded": kappa([p for p in pairs if "uncertain" not in p]),
        "final": weighted({i: F[i][k] for i in A}, STRATA),
        "final_counts": {s: dict(Counter(F[i][k] for i in ids)) for s, ids in STRATA.items()},
    }
nonsym = {s: [i for i in ids if i not in sym] for s, ids in STRATA.items()}
res["direction_correct"]["final_not_symmetric_phrasing"] = weighted({i: F[i][0] for i in A}, nonsym)
res["direction_correct"]["symmetric_phrasing_in_sample"] = {"n": len(sym), "final": dict(Counter(F[i][0] for i in sym))}

# normal-use rule (step 25b) against the final material value, sampled strong restrictions
dec = {(r["perpetrator"], r["victim"]): r["decision"] for r in csv.DictReader(open(a.decisions, encoding="utf-8"))}
cross = Counter((dec.get((S[i]["perpetrator"], S[i]["victim"]), "not_flagged"), F[i][1]) for i in STRATA["strong"])
res["rule_vs_final_strong"] = {f"{d}|material_{m}": n for (d, m), n in sorted(cross.items())}
for label, restricted in (("upper", ("restriction", "needs_review")), ("lower", ("restriction",))):
    pairs = [("yes" if dec.get((S[i]["perpetrator"], S[i]["victim"])) in restricted else "no", F[i][1]) for i in STRATA["strong"]]
    res[f"rule_{label}_vs_final_material"] = kappa(pairs)
sd = Counter()
for i in STRATA["strong"]:
    r = dec.get((S[i]["perpetrator"], S[i]["victim"]))
    if r == "restriction" and "single_dose_perpetrator" in S[i]["condition_types"]:
        sd[F[i][1]] += 1
res["rule_single_dose_restrictions_vs_final"] = dict(sd)
res["final_values"] = {i: {"direction_correct": F[i][0], "material_condition": F[i][1]} for i in sorted(F)}
json.dump(res, open(a.out, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "final_values"}, indent=1))

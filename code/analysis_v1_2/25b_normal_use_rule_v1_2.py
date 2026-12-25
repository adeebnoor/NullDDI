"""NullDDI step 25b v1.2 (NullDDI-revision issue #4): apply a 'normal use' rule to the 150 statements the
condition classifier flagged as strongly restricted, and recompute the share of restricted statements.

A flagged condition is NOT a restriction when it only describes how the drug is normally used:
  product (perpetrator_/victim_specific_product)
    - the quote names the product by generic name, or by a brand whose current labels are a single-ingredient
      product in the drug's usual route and standard formulation (e.g. VIMPAT, PRIFTIN): not a restriction.
      A brand for another formulation (EMSAM transdermal), a combination brand, or a brand named with one of several routes of the drug (XENLETA injection) needs review; a brand absent
      from current labels needs review unless the drug has essentially one formulation (CYMBALTA: all
      duloxetine labels are delayed-release capsules)
    - the quote names a fixed combination, and >= 80% of the drug's labels are that combination
      (e.g. hydrochlorothiazide/triamterene): not a restriction
    - a formulation variant is named (immediate/extended/delayed release, nasal spray, transdermal, oral
      solution, ...): not a restriction if it is the drug's standard form (named in >= 90% of the Dosage
      Forms and Strengths sections of its labels, e.g. delayed-release duloxetine; or immediate release when
      < 50% of labels name an extended-release form) or a route that is the drug's only route; otherwise
      needs review
  specific_route
    - a route named in the quotes is the usual route (>= 50% of labels) of one of the two drugs (e.g.
      daptomycin intravenous, levetiracetam oral tablets alongside an injection study), or no route is named
      at all (classifier error): not a restriction
    - otherwise: restriction
  single_dose_perpetrator
    - the perpetrator's Dosage and Administration sections describe on-demand use (before sexual activity,
      at the onset of migraine) or a one-time treatment in >= 50% of single-ingredient labels (e.g. avanafil): not a restriction; otherwise: restriction
  staggered_administration: always a restriction (the label studied separated dosing)
Dose levels are not strong types in v1.1 and are left unchanged here.

A statement stays restricted if any of its strong types is a restriction; it needs review if none is a
restriction and at least one needs review; otherwise it is reclassified as normal use. Facts come from
step 25a (all openFDA labels). Every decision is written with its reason for pharmacist review (#2).
"""
import argparse, csv, json, re, hashlib
from collections import Counter
from pathlib import Path

STRONG = ["single_dose_perpetrator", "victim_specific_product", "perpetrator_specific_product",
          "specific_route", "staggered_administration"]
VARIANT = re.compile(r"immediate ?- ?release|extended ?- ?release|delayed ?- ?release|sustained ?- ?release|"
                     r"controlled ?- ?release|modified ?- ?release|slow ?- ?release|long ?- ?acting|\b(xr|er|sr|xl|cr|ir|dr|odt)\b|orally disintegrating|"
                     r"nasal spray|intranasal|transdermal|\bpatch\b|oral solution|suspension|sprinkle|"
                     r"intravenous|\biv\b|injection|subcutaneous|intramuscular|inhal|topical|ophthalmic|vaginal|rectal")
ROUTES = {"intravenous": r"intravenous(ly)?|\biv\b|infusion|injection", "subcutaneous": r"subcutaneous(ly)?",
          "intramuscular": r"intramuscular(ly)?|\bim\b", "nasal": r"nasal|intranasal",
          "transdermal": r"transdermal|\bpatch\b", "oral": r"\boral(ly)?\b|\btablets?\b|\bcapsules?\b",
          "respiratory (inhalation)": r"inhal", "topical": r"topical", "ophthalmic": r"ophthalmic"}


FORMKEY = [("immediate release", r"immediate ?- ?release|\bir\b"), ("extended release", r"extended ?- ?release|\b(xr|er|xl)\b"),
           ("delayed release", r"delayed ?- ?release|\bdr\b"), ("sustained release", r"sustained ?- ?release|\bsr\b"), ("slow release", r"slow ?- ?release|long ?- ?acting"),
           ("orally disintegrating", r"orally disintegrating|\bodt\b"), ("oral solution", r"oral solution"),
           ("suspension", r"suspension"), ("nasal spray", r"nasal spray|intranasal"), ("transdermal", r"transdermal|\bpatch\b")]


def form_is_standard(variant, f):
    """The named formulation is how the drug is normally supplied, from the Dosage Forms and Strengths
    sections of its labels: >= 90% of labels name that form, or, for immediate release, < 50% of labels
    name an extended-release form."""
    n = f.get("dfs_labels", 0)
    if n < 3:
        return None
    dt = f.get("dfs_text", {})
    for key, pat in FORMKEY:
        if re.search(pat, variant):
            if key == "immediate release":
                er = dt.get("extended release", 0) / n
                return f"immediate release is the standard form (extended release in {er:.0%} of {n} labels)" if er < 0.5 else None
            share = dt.get(key, 0) / n
            return f"'{key}' is named in {share:.0%} of {n} labels" if share >= 0.9 else None
    return None


MODIFIED = ("extended release", "delayed release", "sustained release", "slow release", "orally disintegrating",
            "oral solution", "suspension", "nasal spray", "transdermal")
NOT_BRAND = {"HCTZ", "QID", "BID", "TID", "AUC", "CMAX", "CYP", "HIV", "USP", "ODT", "MDZ"}


def standard_forms_ok(forms, f):
    """The brand's label includes a plain form (tablet, capsule, injection), or each modified form it names
    is named in >= 50% of the drug's labels (Dosage Forms and Strengths)."""
    n = f.get("dfs_labels", 0)
    mod = [v for v in forms if v in MODIFIED]
    plain = [v for v in forms if v in ("tablet", "capsule", "injection")]
    if not mod or (plain and not set(mod) & {"extended release", "delayed release", "sustained release", "slow release", "transdermal", "nasal spray"}):
        return True
    return n >= 3 and all(f["dfs_text"].get(v, 0) / n >= 0.5 for v in mod)


def single_standard_form(f):
    """The drug is supplied essentially in one form: no modified form in >= 10% of labels, or one in >= 90%."""
    n = f.get("dfs_labels", 0)
    if n < 3:
        return False
    shares = [f["dfs_text"].get(v, 0) / n for v in MODIFIED]
    return max(shares) < 0.10 or max(shares) >= 0.90


def product_decision(d, quotes, f, f_other):
    ql = quotes.lower()
    if f is None:
        return ("needs_review", f"no openFDA label found for {d}")
    partners = [p for p, n in f.get("combo_partners", {}).items() if p in ql and f["labels"] and n / f["labels"] >= 0.8]
    if partners:
        return ("normal_use", f"{d} is marketed mainly as a combination with {partners[0]}")
    other_brands = set((f_other or {}).get("brands", []))
    caps = {w.lower() for w in re.findall(r"\b[A-Z][A-Z]{3,}\b", quotes) if w not in NOT_BRAND}
    qn = re.sub(r"[-/®™]", " ", ql)
    own = {b for b in f.get("brand_facts", {}) if not b.startswith(d)
           and re.search(r"\b" + re.escape(re.sub(r"[-/]", " ", b)) + r"\b", qn)}
    own = {b for b in own if not any(b != o and b in o for o in own)}   # keep the most specific brand (TIROSINT-SOL, not TIROSINT)
    combo = [p for p in f.get("combo_partners", {}) if re.search(re.escape(p) + r"\s*(/|and)\s*" + re.escape(d) + "|" + re.escape(d) + r"\s*(/|and)\s*" + re.escape(p), ql)]
    if combo:
        return ("needs_review", f"combination with {combo[0]} named, not the usual product of {d}")
    unknown = {c for c in caps if c not in own and c != d and not any(c in b for b in other_brands)
               and not any(c in b for b in f.get("brands", [])) and c not in d}
    v = VARIANT.search(ql)
    if v and routes_in(v.group(0)) and routes_in(v.group(0)) <= main_routes(f, 0.5) and not own and not unknown:
        return ("normal_use", f"variant '{v.group(0)}' is given by {d}'s usual route")
    if v and not own and not unknown:
        r = form_is_standard(v.group(0), f)
        return ("normal_use", r) if r else ("needs_review", f"formulation variant named: '{v.group(0)}'")
    for b in own:
        bf = f["brand_facts"][b]
        if not bf["single"]:
            return ("needs_review", f"brand '{b}' is a combination product")
        if bf["routes"] and not set(bf["routes"]) & main_routes(f, 0.5):
            return ("needs_review", f"brand '{b}' is given by a non-usual route ({sorted(bf['routes'])})")
        if not standard_forms_ok(bf["dfs_text"], f):
            return ("needs_review", f"brand '{b}' is a non-standard formulation ({sorted(set(bf['dfs_text']) & set(MODIFIED))})")
    if v and routes_in(v.group(0)):
        tot = sum(f["routes"].values()) or 1
        share = max(f["routes"].get(r, 0) for r in routes_in(v.group(0))) / tot
        if share < 0.6 and sum(1 for n in f["routes"].values() if n / tot >= 0.10) > 1:
            return ("needs_review", f"'{v.group(0)}' names one of several routes of {d} ({share:.0%} of labels)")
    if unknown and not single_standard_form(f):
        return ("needs_review", f"brand {sorted(unknown)} not in current openFDA labels and {d} has several formulations")
    if v:
        r = form_is_standard(v.group(0), f)
        if not r and not (own or unknown):
            return ("needs_review", f"formulation variant named: '{v.group(0)}'")
    what = f"brand {sorted(own | unknown)}" if own or unknown else "generic name"
    return ("normal_use", f"product named by {what}, a standard formulation of {d}")


def routes_in(text):
    t = text.lower()
    return {r for r, p in ROUTES.items() if re.search(p, t)}


def main_routes(f, share=0.95):
    tot = sum(f["routes"].values()) or 1
    return {r for r, n in f["routes"].items() if n / tot >= share}


def decide(x, facts):
    quotes = " | ".join(x["condition_quotes"])
    ql = quotes.lower()
    P, V = x["perpetrator"].lower(), x["victim"].lower()
    out = {}
    for t in [t for t in STRONG if t in x["condition_types"]]:
        if t == "staggered_administration":
            out[t] = ("restriction", "separated dosing studied")
        elif t == "single_dose_perpetrator":
            f = facts.get(P)
            if f and f["single_ingredient_labels"] and f["ondemand_labels"] / f["single_ingredient_labels"] >= 0.5:
                out[t] = ("normal_use", f"{P}: on-demand/single-dose use in {f['ondemand_labels']}/{f['single_ingredient_labels']} labels")
            else:
                out[t] = ("restriction", f"{P}: not used as a single dose in its labels")
        elif t == "specific_route":
            named = routes_in(quotes)
            if not named:
                out[t] = ("normal_use", "no route named in the quotes (classifier error)")
                continue
            usual = set()
            for d in (P, V):
                if d in facts:
                    usual |= main_routes(facts[d], 0.5)
            if named & usual:
                out[t] = ("normal_use", f"a usual route is among the named route(s) {sorted(named)}")
            else:
                out[t] = ("restriction", f"route(s) {sorted(named - usual)} not the usual route of either drug")
        else:
            d = P if t.startswith("perpetrator") else V
            out[t] = product_decision(d, quotes, facts.get(d), facts.get(V if d == P else P))
    vals = [v[0] for v in out.values()]
    final = "restriction" if "restriction" in vals else "needs_review" if "needs_review" in vals else "normal_use"
    return final, out


def load_expert(path):
    """Expert decisions (issue #2/#4): statements judged by the pharmacist review; keyed by directional rxcui pair."""
    if not path:
        return {}
    return {(r["perpetrator_rxcui"], r["victim_rxcui"]): r for r in csv.DictReader(open(path, encoding="utf-8"))}


def decide_final(x, facts, expert):
    """Rule decision, replaced by the expert decision where the pharmacist review judged the statement."""
    final, per = decide(x, facts)
    e = expert.get((x["perpetrator_rxcui"], x["victim_rxcui"]))
    if e:
        per = dict(per); per["expert"] = (e["expert_decision"], f"{e['statement_id']}: rule gave {final}, " + e["basis"].replace("; ", ", ").replace("=", " "))
        final = e["expert_decision"]
    return final, per


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--condition", required=True)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--expert")   # v1.2.1: results/pharmacist_review/expert_decisions_v1_2.csv
    a = ap.parse_args()
    facts = json.load(open(a.facts))
    expert = load_expert(a.expert)
    rows = [json.loads(l) for l in open(a.condition, encoding="utf-8")]
    d = [x for x in rows if x["kind"] == "directional"]
    flagged = [x for x in d if x.get("condition_llm") == "conditional" and set(x.get("condition_types", [])) & set(STRONG)]
    res = []
    for x in flagged:
        final, per = decide_final(x, facts, expert)
        res.append({"perpetrator": x["perpetrator"], "victim": x["victim"], "condition_types": ";".join(x["condition_types"]),
                    "decision": final, "per_type": "; ".join(f"{k}={v[0]} ({v[1]})" for k, v in per.items()),
                    "quotes": " | ".join(q[:200] for q in x["condition_quotes"][:3])})
    c = Counter(r["decision"] for r in res)
    n = len(d)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with open(out / "normal_use_decisions_v1_2.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(res[0])); w.writeheader(); w.writerows(sorted(res, key=lambda r: (r["decision"], r["perpetrator"])))
    pt = Counter((t, v.split("=")[1].split(" ")[0]) for r in res for v in r["per_type"].split("; ") for t in [v.split("=")[0]] if t != "expert")
    summ = {"script": "25b_normal_use_rule_v1_2.py", "version": "1.2.1" if expert else "1.2.0",
            "condition_sha256": hashlib.sha256(Path(a.condition).read_bytes()).hexdigest(),
            "directional_statements": n, "flagged_strong_v1_1": len(flagged),
            "share_v1_1": round(len(flagged) / n, 4), "decisions": dict(c),
            "share_after_rule_restriction_only": round(c["restriction"] / n, 4),
            "share_after_rule_if_all_review_are_restrictions": round((c["restriction"] + c["needs_review"]) / n, 4),
            "expert_overrides": [r["per_type"].split("expert=")[1] for r in res if "expert=" in r["per_type"]],
            "by_type": {f"{t}:{v}": k for (t, v), k in sorted(pt.items())}}
    (out / "normal_use_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()

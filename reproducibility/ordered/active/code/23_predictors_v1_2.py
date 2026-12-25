"""NullDDI step 23 v1.2: predictor experiments for manuscript v1.2, in ONE run (replaces the separate
runs of steps 17, 18 and 22, whose documented-pair rates differed: 62.9/47.6 vs 63.1/48.6).

Changes requested by the co-author review (NullDDI-revision issues #5 and #6):
  #5  Positives restricted to pharmacokinetic interactions, because 93% of documented negatives are PK-only
      and a predictor flagging a PD interaction may be right. DDInter's downloadable files carry no
      mechanism, so PK positives are defined from open sources:
        pk_ddinter  DDInter-listed pairs for which the FDA CYP/transporter tables give an expected
                    perpetrator -> target -> victim path in either direction (step 05, grade "expected")
        pk_index    FDA clinical index pairs: strong inhibitor or inducer -> sensitive substrate of the
                    same enzyme (as used for the language-model positives, step 09b), DDInter-listed or not
      --positives pk = pk_ddinter | pk_index (main analysis); --positives ddinter = all DDInter pairs (v1.1
      design, reported in the SI as scores on documented negatives, not as false alarms).
  #6  Remedy experiment with drug-disjoint splits of the documented pairs:
        pair    v1.1 design (5 folds over documented pairs)
        cold    5 groups of drugs; test = documented pairs with a drug in the held-out group,
                training documented negatives = pairs with no drug in that group
        strict  as cold, and the test pair's other drug must not occur in any training documented pair
  Random, drug-matched and degree-weighted control negatives (step 22) are drawn in the same run, so every
  documented-pair rate and every control rate comes from the same models.

Unchanged from v1.1: features (Morgan r=2, 1,024 bits + ATC level 2; OR/AND pair encoding), models
(logistic regression C=0.5; histogram gradient boosting 300 iterations; optional DeepDDI-style SSP MLP),
seeds 1000+s, 80/20 split of positives, random training negatives equal in number to positives,
threshold = 90% sensitivity on held-out positives, documented pairs removed from all training sets.

Usage (step 17 arguments plus --tables):
  python 23_predictors_v1_2.py --rxnorm ... --ddinter ... --wikidata ... --pairs ... --condition ... \
      --tables data/raw/fda_ddi_tables --positives pk --remedy-split pair,cold,strict --ssp \
      --out data/interim/v1_2/predictors_pk.json
  Add --dry-run to print set sizes and stop before training.
"""
import argparse, hashlib, importlib.util, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

VERSION = "1.2.0"
here = Path(__file__).resolve().parent


# ---------------------------------------------------------------- pure helpers (unit-tested)
def pk_index_pairs(roles, drugs):
    """Unordered pairs: strong inhibitor/inducer -> sensitive substrate of the same enzyme (FDA index)."""
    out = set()
    for p, rp in roles.items():
        if p.startswith("NAME:") or p not in drugs:
            continue
        strong = {t for role, st, t, _ in rp if role in ("inhibitor", "inducer") and st == "strong"}
        if not strong:
            continue
        for v, rv in roles.items():
            if v == p or v.startswith("NAME:") or v not in drugs:
                continue
            if strong & {t for role, st, t, _ in rv if role == "substrate" and st == "sensitive"}:
                out.add(tuple(sorted((p, v))))
    return out


def pk_ddinter_pairs(ddinter_pairs, roles, classify):
    """DDInter-listed pairs with an FDA-table PK path graded 'expected' in either direction."""
    return {k for k in ddinter_pairs if classify(k[0], k[1], roles)[0] == "B_path_expected"}


def drug_folds(docs, seed, k=5, strict=False):
    """Drug-disjoint folds over documented pairs. Returns [(train_docs, test_docs), ...]."""
    ds = sorted({d for pr in docs for d in pr})
    random.Random(seed).shuffle(ds)
    grp = {d: i % k for i, d in enumerate(ds)}
    folds = []
    for f in range(k):
        train = [pr for pr in docs if grp[pr[0]] != f and grp[pr[1]] != f]
        test = [pr for pr in docs if grp[pr[0]] == f or grp[pr[1]] == f]
        if strict:
            seen = {d for pr in train for d in pr}
            test = [pr for pr in test if pr[0] not in seen and pr[1] not in seen]
        folds.append((train, test))
    return folds


def pair_folds(docs, seed, k=5):
    order = sorted(docs); random.Random(seed).shuffle(order)
    folds = [order[i::k] for i in range(k)]
    return [([p for j in range(k) if j != f for p in folds[j]], folds[f]) for f in range(k)]


def sha256(p):
    p = Path(p)
    if p.is_dir():
        h = hashlib.sha256()
        for f in sorted(x for x in p.rglob("*") if x.is_file()):
            h.update(f.name.encode()); h.update(f.read_bytes())
        return h.hexdigest()
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--tables", required=True)
    ap.add_argument("--positives", choices=("pk", "ddinter"), default="pk")
    ap.add_argument("--remedy-split", default="pair,cold,strict")
    ap.add_argument("--ssp", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--min-positives", type=int, default=500)
    mine, rest = ap.parse_known_args()
    splits = [s for s in mine.remedy_split.split(",") if s]
    assert set(splits) <= {"pair", "cold", "strict"}, splits

    # step 17 data preparation, unchanged (features, DDInter pairs, documented pairs and their sets)
    src = (here / "17_predictor_negatives.py").read_text()
    prep = src[: src.index("for seed in range(a.seeds):")]
    sys.argv = [sys.argv[0]] + rest
    g = {"__file__": str(here / "17_predictor_negatives.py"), "__name__": "prep17"}
    exec(compile(prep, "17_prep", "exec"), g)
    a, tb, ex, lex, drugs, smiles, pos, nd_all, N_doc, N_doc2, N_listed, N_cond, dd_drugs, X = (g[k] for k in (
        "a", "tb", "ex", "lex", "drugs", "smiles", "pos", "nd_all", "N_doc", "N_doc2", "N_listed", "N_cond", "dd_drugs", "X"))

    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score

    roles, *_ = tb.build_roles(mine.tables, ex, lex)
    idx = pk_index_pairs(roles, drugs)
    pkd = pk_ddinter_pairs(set(pos), roles, tb.classify)
    if mine.positives == "pk":
        P_all = sorted(k for k in (pkd | idx) if k not in nd_all and k[0] in drugs and k[1] in drugs)
    else:
        P_all = sorted(k for k in pos if k not in nd_all)
        if len(P_all) > a.max_pos:
            P_all = random.Random(7).sample(P_all, a.max_pos)
    excl = set(pos) | nd_all | set(P_all)            # never use a listed, documented or positive pair as a negative
    universe = sorted(set(dd_drugs) | {d for k in P_all for d in k})
    deg = Counter(d for k in pos for d in k)
    deg_drugs = sorted(set(dd_drugs)); w = np.array([deg[d] for d in deg_drugs], float); w /= w.sum()
    # Stable input order for sampling. The original set iteration varied across processes.
    N_doc, N_doc2, N_listed, N_cond = map(sorted, (N_doc, N_doc2, N_listed, N_cond))
    doc_drugs = [d for k in N_doc for d in k]
    docs = sorted(N_doc)

    sizes = {"positives_mode": mine.positives, "positives_used": len(P_all), "pk_ddinter": len(pkd),
             "pk_index": len(idx), "pk_overlap": len(pkd & idx), "ddinter_pairs_featurised": len(pos),
             "negative_drug_universe": len(universe), "N_doc": len(N_doc), "N_doc2": len(N_doc2),
             "N_listed": len(N_listed), "N_conditional": len(N_cond)}
    for sp in splits:
        fs = pair_folds(docs, 500) if sp == "pair" else drug_folds(docs, 500, strict=(sp == "strict"))
        sizes[f"remedy_{sp}_test_sizes_seed0"] = [len(t) for _, t in fs]
        sizes[f"remedy_{sp}_train_sizes_seed0"] = [len(t) for t, _ in fs]
    print(json.dumps(sizes, indent=1), flush=True)
    if mine.dry_run:
        return
    if len(P_all) < mine.min_positives:
        raise SystemExit(f"only {len(P_all)} positives; check the FDA tables and the RxNorm mapping before training")

    if mine.ssp:
        from sklearn.neural_network import MLPClassifier
        from rdkit import Chem, DataStructs
        from rdkit.Chem import rdFingerprintGenerator
        gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
        bv = {d: gen.GetFingerprint(Chem.MolFromSmiles(smiles[d])) for d in drugs}
        ref = random.Random(11).sample(sorted(drugs), min(512, len(drugs))); refv = [bv[r] for r in ref]   # 512 as in step 18
        dl = sorted(drugs); di = {d: i for i, d in enumerate(dl)}
        S = np.array([DataStructs.BulkTanimotoSimilarity(bv[d], refv) for d in dl], dtype=np.float32)
        def Xssp(keys):
            ia = np.array([di[p] for p, q in keys]); ib = np.array([di[q] for p, q in keys])
            return np.concatenate([S[ia] + S[ib], np.abs(S[ia] - S[ib])], axis=1)

    res, flips, remedy = defaultdict(list), defaultdict(list), defaultdict(list)
    for seed in range(a.seeds):
        rng = random.Random(1000 + seed); nrng = np.random.default_rng(5000 + seed)
        P = P_all[:]; rng.shuffle(P); cut = int(0.8 * len(P)); Ptr, Pte = P[:cut], P[cut:]
        def rand_pairs(n, banned, draw):
            s, tries = set(), 0
            while len(s) < n and tries < 200 * n:
                tries += 1
                u, v = draw()
                if u == v:
                    continue
                k = tuple(sorted((u, v)))
                if k not in excl and k not in banned:
                    s.add(k)
            return sorted(s)
        uni = lambda: tuple(rng.sample(universe, 2))
        Rte = rand_pairs(len(Pte), set(), uni); Rtr = rand_pairs(len(Ptr), set(Rte), uni)
        n_ctrl = 5 * len(N_doc)
        R_drug = rand_pairs(n_ctrl, set(Rtr), lambda: (rng.choice(doc_drugs), rng.choice(doc_drugs)))
        R_deg = rand_pairs(n_ctrl, set(Rtr), lambda: tuple(nrng.choice(deg_drugs, 2, p=w)))
        Xtr = X(Ptr + Rtr); ytr = np.r_[np.ones(len(Ptr)), np.zeros(len(Rtr))]
        models = [("logreg", lambda: LogisticRegression(C=0.5, max_iter=2000), X),
                  ("gboost", lambda: HistGradientBoostingClassifier(max_iter=300, random_state=seed), X)]
        if mine.ssp:
            models.append(("ssp_mlp", lambda: MLPClassifier(hidden_layer_sizes=(256, 64), max_iter=60,
                                                             early_stopping=True, random_state=seed), Xssp))
        for name, make, F in models:
            mdl = make().fit(F(Ptr + Rtr), ytr)
            s = lambda keys: mdl.predict_proba(F(keys))[:, 1] if keys else np.array([])
            sp_, sr, sd, sg, sn, sn2, sl, sc = (s(k) for k in (Pte, Rte, R_drug, R_deg, N_doc, N_doc2, N_listed, N_cond))
            thr = np.quantile(sp_, 0.10)
            fpr = lambda x: float((x >= thr).mean()) if len(x) else None
            auc = lambda neg: float(roc_auc_score(np.r_[np.ones(len(sp_)), np.zeros(len(neg))], np.r_[sp_, neg])) if len(neg) else None
            res[name].append({"seed": seed, "fpr_random": fpr(sr), "fpr_drug_matched": fpr(sd), "fpr_degree_weighted": fpr(sg),
                              "fpr_documented": fpr(sn), "fpr_documented_N2": fpr(sn2), "fpr_documented_but_listed": fpr(sl),
                              "fpr_conditional": fpr(sc), "auc_random": auc(sr), "auc_drug_matched": auc(sd),
                              "auc_degree_weighted": auc(sg), "auc_documented": auc(sn), "auc_documented_N2": auc(sn2),
                              "documented_minus_drug_matched": fpr(sn) - fpr(sd)})
            flips[name].append((sn >= thr).astype(int))
        # remedy (gradient boosting, as in v1.1): with vs without documented negatives, per split design
        base = HistGradientBoostingClassifier(max_iter=300, random_state=seed).fit(Xtr, ytr)
        bthr = np.quantile(base.predict_proba(X(Pte))[:, 1], 0.10); br = base.predict_proba(X(Rte))[:, 1]
        for sp in splits:
            fs = pair_folds(docs, 500 + seed) if sp == "pair" else drug_folds(docs, 500 + seed, strict=(sp == "strict"))
            for f, (train_docs, test) in enumerate(fs):
                if not test:
                    continue
                Xi = X(Ptr + Rtr + train_docs); yi = np.r_[ytr, np.zeros(len(train_docs))]
                wi = np.r_[np.ones(len(Ptr) + len(Rtr)), np.full(len(train_docs), 5.0)]
                m = HistGradientBoostingClassifier(max_iter=300, random_state=seed).fit(Xi, yi, sample_weight=wi)
                ip = m.predict_proba(X(Pte))[:, 1]; ithr = np.quantile(ip, 0.10); ir = m.predict_proba(X(Rte))[:, 1]
                bt = base.predict_proba(X(test))[:, 1]; it = m.predict_proba(X(test))[:, 1]
                bp = base.predict_proba(X(Pte))[:, 1]
                remedy[sp].append({"seed": seed, "fold": f, "n_train_docs": len(train_docs), "n_test_docs": len(test),
                                   "fpr_documented_without": float((bt >= bthr).mean()), "fpr_documented_with": float((it >= ithr).mean()),
                                   "fpr_random_without": float((br >= bthr).mean()), "fpr_random_with": float((ir >= ithr).mean()),
                                   "auc_random_without": float(roc_auc_score(np.r_[np.ones(len(bp)), np.zeros(len(br))], np.r_[bp, br])),
                                   "auc_random_with": float(roc_auc_score(np.r_[np.ones(len(ip)), np.zeros(len(ir))], np.r_[ip, ir]))})
        print("seed", seed, "done", flush=True)

    def agg(rows, skip=("seed", "fold")):
        keys = [k for k in rows[0] if k not in skip]
        def ms(vals):
            return [round(float(np.mean(vals)), 4), round(float(np.std(vals)), 4)] if vals else None
        return {k: ms([r[k] for r in rows if r[k] is not None]) for k in keys}
    summ = {}
    for name, rows in res.items():
        summ[name] = agg(rows)
        Fm = np.array(flips[name])
        summ[name]["documented_pairs_flagged_in_all_seeds"] = float((Fm.min(0) == 1).mean())
        summ[name]["documented_pairs_unstable_across_seeds"] = float(((Fm.min(0) == 0) & (Fm.max(0) == 1)).mean())
        summ[name]["seeds_documented_above_drug_matched"] = int(sum(r["documented_minus_drug_matched"] > 0 for r in rows))
    rem = {}
    for sp, rows in remedy.items():
        # pooled over folds, weighted by test size, then mean/SD over seeds
        per_seed = []
        for s in sorted({r["seed"] for r in rows}):
            rs = [r for r in rows if r["seed"] == s]; n = sum(r["n_test_docs"] for r in rs)
            per_seed.append({"without": sum(r["fpr_documented_without"] * r["n_test_docs"] for r in rs) / n,
                             "with": sum(r["fpr_documented_with"] * r["n_test_docs"] for r in rs) / n})
        rem[sp] = {"by_fold_mean_sd": agg(rows),
                   "pooled_fpr_documented_without": [round(float(np.mean([x["without"] for x in per_seed])), 4), round(float(np.std([x["without"] for x in per_seed])), 4)],
                   "pooled_fpr_documented_with": [round(float(np.mean([x["with"] for x in per_seed])), 4), round(float(np.std([x["with"] for x in per_seed])), 4)],
                   "relative_reduction": round(1 - np.mean([x["with"] for x in per_seed]) / np.mean([x["without"] for x in per_seed]), 4)}
    inputs = {k: getattr(a, k) for k in ("rxnorm", "ddinter", "wikidata", "pairs", "condition")}
    inputs["tables"] = mine.tables
    out = {"script": "23_predictors_v1_2.py", "version": VERSION, "sizes": sizes,
           "input_sha256": {k: sha256(v) for k, v in inputs.items()},
           "summary_mean_sd_over_seeds": summ, "remedy": rem, "per_seed": res, "remedy_rows": remedy}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("sizes", "summary_mean_sd_over_seeds", "remedy")}, indent=1))


if __name__ == "__main__":
    main()

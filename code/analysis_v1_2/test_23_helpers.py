"""Unit tests for the pure helpers of step 23 (no data files needed): python -m pytest test_23_helpers.py"""
import importlib.util
from pathlib import Path

here = Path(__file__).resolve().parent
def load(name, fn):
    spec = importlib.util.spec_from_file_location(name, here / fn)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
s23 = load("s23", "23_predictors_v1_2.py")
tb = load("tb", "05_tier_b_fda_tables.py")

ROLES = {
    "ketoconazole": {("inhibitor", "strong", "3A", "index_2-2")},
    "rifampin": {("inducer", "strong", "3A", "index_2-3"), ("inhibitor", "unspecified", "OATP1B1", "table1")},
    "fluconazole": {("inhibitor", "moderate", "3A", "table1")},
    "midazolam": {("substrate", "sensitive", "3A", "index_2-1")},
    "lovastatin": {("substrate", "sensitive", "3A", "index_2-1")},
    "rosuvastatin": {("substrate", "unspecified", "OATP1B1", "table1")},
    "metformin": {("substrate", "unspecified", "OCT2", "table1")},
    "NAME:unmapped": {("inhibitor", "strong", "3A", "table1")},
}
DRUGS = {k for k in ROLES if not k.startswith("NAME:")}


def test_index_pairs_strong_to_sensitive_only():
    got = s23.pk_index_pairs(ROLES, DRUGS)
    assert got == {("ketoconazole", "midazolam"), ("ketoconazole", "lovastatin"),
                   ("midazolam", "rifampin"), ("lovastatin", "rifampin")}
    assert not any("fluconazole" in k for k in got)          # moderate inhibitor is not an index pair
    assert not any("NAME:unmapped" in k for k in got)


def test_index_pairs_need_featurised_drugs():
    assert s23.pk_index_pairs(ROLES, DRUGS - {"midazolam"}) == {("ketoconazole", "lovastatin"), ("lovastatin", "rifampin")}


def test_pk_ddinter_keeps_expected_paths_only():
    listed = {("fluconazole", "midazolam"), ("rifampin", "rosuvastatin"), ("metformin", "midazolam"),
              ("ketoconazole", "metformin")}
    got = s23.pk_ddinter_pairs(listed, ROLES, tb.classify)
    assert got == {("fluconazole", "midazolam"), ("rifampin", "rosuvastatin")}


DOCS = sorted({tuple(sorted((f"d{i}", f"d{j}"))) for i in range(30) for j in range(i + 1, 30) if (i * 7 + j * 3) % 5 == 0})


def test_cold_folds_no_heldout_drug_in_training():
    folds = s23.drug_folds(DOCS, 1, k=5)
    assert sum(len(t) for _, t in folds) >= len(DOCS)          # a pair can be tested in two folds (one per drug group)
    for train, test in folds:
        held = {d for pr in test for d in pr} - {d for pr in train for d in pr}
        assert held and all(pr[0] in held or pr[1] in held for pr in test)
        assert not set(train) & set(test)


def test_strict_folds_share_no_drug_with_training():
    for train, test in s23.drug_folds(DOCS, 1, k=5, strict=True):
        seen = {d for pr in train for d in pr}
        assert all(pr[0] not in seen and pr[1] not in seen for pr in test)
        assert not set(train) & set(test)


def test_pair_folds_partition():
    folds = s23.pair_folds(DOCS, 1)
    tests = [p for _, t in folds for p in t]
    assert sorted(tests) == DOCS
    for train, test in folds:
        assert not set(train) & set(test) and len(train) + len(test) == len(DOCS)


def test_folds_deterministic():
    assert s23.drug_folds(DOCS, 3, strict=True) == s23.drug_folds(DOCS, 3, strict=True)

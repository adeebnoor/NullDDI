# Pharmacist review (#2, #4): final results, 3 Dec 2026

Computed by `code/31_pharmacist_review_v1_2.py` → `pharmacist_review_v1_2.json` (all numbers below, plus the final value of every sampled statement). The three sheets are kept off `main` because they identify the reviewers. Design: SI S16 (fixed before any sheet was returned).

## Conduct
- Sample: 200 directional statements, two strata (80 of the 150 strong restrictions, 120 of the 882 others), seed 20261123.
- Reviewer A: full sheet, condition field recoded with the protocol definition (30 Nov).
- Reviewer B: the first sheet was built from reviewer A's file and is not used; a blank packet (new order, seed 20261201; direction and material condition) was returned on 1 Dec.
- A third clinical pharmacist, who did not code the sheets, settled the 27 statements on which A and B differed (returned 3 Dec).
- All three declared in writing that no AI tool was used.

## Agreement between A and B
| Field | Raw | κ (uncertain as a category) | κ (uncertain excluded) |
|---|---|---|---|
| Direction correct | 188/200 (94.0%) | 0.67 | not estimable (174/174 agree) |
| Condition clinically material | 181/200 (90.5%) | 0.51 | 0.56 (197) |

## Final values (agreed, or settled by the third pharmacist)
| Field | Strong (80) | Others (120) | Corpus (weighted) |
|---|---|---|---|
| Direction correct | 76 (95.0%) | 105 (87.5%) | 88.6% (83.5–93.7) |
| Direction correct, not symmetric phrasing (187) | 76/79 | 104/108 | 96.3% (93.2–99.4) |
| **Condition clinically material** | 16 (20.0%; 12.7–30.0) | 5 (4.2%; 1.8–9.4) | **6.5% (3.2–9.8)** |

Per reviewer before adjudication: material 6.8% (A) and 4.7% (B); direction 88.9% (A) and 87.2% (B). v1.1 reported 14.5%.

## The normal-use rule against the pharmacists (80 sampled strong restrictions)
| Rule | Material | Not material |
|---|---|---|
| Restriction | 7 | 24 |
| Needs review | 6 | 15 |
| Normal use | 3 | 25 |

κ = 0.11 (review counted as restriction), 0.05 (review counted as normal use). The rule's total (6.6–9.7%) matches the pharmacists' 6.5%, but the statements differ: the pharmacists judged 18 of the 23 sampled single-dose restrictions extendable. The text now reports the pharmacists' estimate as the main figure and calls rule-based population counts approximate. The largest pair in the restricted NHANES count (levothyroxine with omeprazole, NDDI-00888) is a restriction the third pharmacist confirmed.

## Co-author cases → rule (steps 25b–25c v1.2.1, `expert_decisions_v1_2.csv`)
| Case | Decision | Basis |
|---|---|---|
| NDDI-00843 metoclopramide → zolmitriptan | normal use (rule: restriction) | reviewer A: both taken per migraine episode |
| NDDI-00259 carbamazepine → lacosamide | normal use (rule: review) | in the sample; A and B differed; third pharmacist: not material |
| NDDI-00304 lefamulin → midazolam | restriction (rule: review) | A and B: material |
| NDDI-00091 avanafil → amlodipine | normal use (rule: normal use) | reviewer A |

After the expert decisions: 50 normal use, 68 restrictions, 32 for review (restricted share 6.6–9.7%). NHANES rerun with the new condition files: identical to before (no participant's pair changes status).

# Step 23 (v1.2) — v1.1 design for the SI (`--positives ddinter`): run of 26 Nov 2026

Same script, inputs and seeds as `RESULTS_pk_2026-11-26.md`; positives = 30000 DDInter pairs (all mechanisms, the v1.1 design). Output: `predictors_ddinter_SI.json`. For the SI, these are scores on documented PK negatives, not false alarms (issue #5). One run now gives every number of steps 17, 18 and 22, which removes the 62.9/63.1 and 47.6/48.6 mismatch.

## Positive calls at 90% sensitivity (mean ± SD over 5 seeds, %)
| Model | Random | Degree-weighted | Drug-matched | Documented | Documented, both directions | Documented but DDInter-listed | Documented − drug-matched (points) | Seeds documented > drug-matched | AUROC random / documented |
|---|---|---|---|---|---|---|---|---|---|
| Logistic regression | 36.9 ± 1.0 | 77.9 ± 1.0 | 53.2 ± 1.8 | 62.8 ± 1.3 | 54.4 ± 2.3 | 96.1 ± 0.3 | 9.6 ± 1.0 | 5/5 | 0.855 / 0.715 |
| Gradient boosting | 28.9 ± 0.4 | 65.7 ± 1.0 | 38.6 ± 1.8 | 47.2 ± 1.3 | 38.6 ± 5.9 | 96.8 ± 0.8 | 8.6 ± 0.7 | 5/5 | 0.889 / 0.779 |
| DeepDDI-style SSP MLP | 41.3 ± 1.6 | 70.7 ± 0.7 | 56.3 ± 2.5 | 63.7 ± 3.1 | 58.9 ± 3.7 | 96.5 ± 0.9 | 7.4 ± 2.2 | 5/5 | 0.839 / 0.705 |

## Remedy (gradient boosting)
| Split | Test documented pairs per fold | Rate on test documented pairs, without (%) | with (%) | Effect | AUROC on random pairs, without → with |
|---|---|---|---|---|---|
| pair (v1.1 design) | 79.2 | 47.2 ± 1.3 | 33.2 ± 0.8 | reduction of 29.7% | 0.889 → 0.888 |
| cold (drug-disjoint) | 142.6 | 47.1 ± 1.6 | 41.1 ± 1.7 | reduction of 12.9% | 0.889 → 0.888 |
| strict (drug-disjoint, both drugs unseen) | 41.1 | 48.8 ± 1.3 | 50.4 ± 1.8 | increase of 3.4% | 0.889 → 0.888 |

Reading: the v1.1 numbers are reproduced in one run (pair split: a 30% reduction). With test drugs held out of the training documented pairs the reduction falls to 13% (cold) and disappears (strict). Together with the PK-positive run, the remedy claim has to be restated as dependent on shared drugs.

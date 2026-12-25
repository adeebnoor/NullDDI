# Step 23 (v1.2) — predictors with PK positives: run of 26 Nov 2026

Script: `code/23_predictors_v1_2.py` v1.2.0, `--positives pk --remedy-split pair,cold,strict --ssp`, 5 seeds. Output: `predictors_pk.json` (this folder). Issues #5 and #6.

## Sets
PK positives 1590 (1276 DDInter-listed pairs with an expected FDA-table PK path, 703 FDA index pairs, 382 in both). Documented negatives 396 (71 documented in both directions); 236 documented pairs listed by DDInter and 69 conditional pairs reported separately.

## False-positive rate at 90% sensitivity (mean ± SD over 5 seeds, %)
| Model | Random | Degree-weighted | Drug-matched | Documented | Documented, both directions | Documented − drug-matched (points) | Seeds documented > drug-matched | AUROC random / documented |
|---|---|---|---|---|---|---|---|---|
| Logistic regression | 1.3 ± 0.0 | 3.7 ± 0.4 | 7.0 ± 1.0 | 10.2 ± 1.3 | 5.3 ± 1.4 | 3.2 ± 1.2 | 5/5 | 0.995 / 0.952 |
| Gradient boosting | 0.6 ± 0.4 | 2.3 ± 0.1 | 4.2 ± 0.8 | 6.3 ± 1.4 | 4.2 ± 2.0 | 2.1 ± 1.0 | 5/5 | 0.997 / 0.967 |
| DeepDDI-style SSP MLP | 7.0 ± 2.2 | 13.1 ± 3.0 | 23.7 ± 3.8 | 28.0 ± 3.6 | 19.4 ± 4.5 | 4.4 ± 1.5 | 5/5 | 0.970 / 0.870 |

Reading: with PK-only positives, every model separates positives from random pairs almost perfectly, and absolute rates on documented negatives are low. Documented negatives still receive more positive calls than random pairs of the same drugs in every seed, by 2–4 points. The v1.1 ratio (1.5–1.7 times random) does not carry over to this design and should not be quoted for it.

## Remedy (gradient boosting): adding documented negatives to training
| Split | Test documented pairs per fold | FPR on test documented pairs, without (%) | with (%) | Effect | AUROC on random pairs, without → with |
|---|---|---|---|---|---|
| pair (v1.1 design) | 79.2 | 6.3 ± 1.4 | 5.0 ± 0.8 | reduction of 21.6% | 0.997 → 0.995 |
| cold (drug-disjoint) | 142.6 | 6.2 ± 1.2 | 7.3 ± 0.9 | increase of 17.2% | 0.997 → 0.996 |
| strict (drug-disjoint, both drugs unseen) | 41.1 | 4.8 ± 1.4 | 8.3 ± 1.9 | increase of 73.6% | 0.997 → 0.996 |

Reading: the reduction is seen only when test pairs share drugs with the training documented pairs (pair split: a 22% reduction here, 30% in v1.1). Under drug-disjoint splits the rate rises. The v1.1 remedy claim does not hold and will be reported as such.

## Input SHA-256
- `rxnorm`: `02510080243f81eef66f785725414b324dfb759a6b6da30a7c0c78f586ff97ad`
- `ddinter`: `8d4a27b529f5fb44a4e02cc5303a18e30efe23b4643c513f26621d77a7aa53d4`
- `wikidata`: `a021b87e998c96429360404d8f00017c49a911beadf2e02d6c94ee04a0b55037`
- `pairs`: `6167fbaad0e49c9f75112f23e91fe137c2aaa45d27e998055019691567b42b7a`
- `condition`: `1c1a25dd75f089606818fa096063925687aa9e5fbedd61f5e14688b3cd4ea3db`
- `tables`: `9f2333be8ddbac8cace2ea816b8dc1affe6953f95c42df65c42079f26f36e023`

Inputs are the v1.1 inputs used for steps 17/18/22 (DDInter 2.0 downloads, FDA DDI tables, RxNorm 2026-11-17, Wikidata 2026-11-20, release v0.1 pairs, condition labels v1.2). The SI run (`--positives ddinter`) is in `RESULTS_ddinter_SI_2026-11-26.md`.

# Reproducing the reference and the predictor checks

Start with the [issue 13 replay guide](../reproducibility/issue-13/). The public pipeline requires historical RxNorm and FDA snapshots. A live API request will not recreate the November 2026 responses. SI Table S1 identifies the inputs, and S13 describes the build order.

- Run `python reproducibility/issue-13/unpack.py ../nullddi-replay` from the repository root to restore the complete private kit. Run step 04 with the published accepted units and the step 07 v1.1 numeric table. The replay also reconstructs candidate provenance from the public evidence CSV.
- For a data-only restore from the assembled snapshot ZIP, [fetch_inputs.py](fetch_inputs.py) uses [inputs.json](inputs.json) to verify the eight allowlisted inputs before writing a new directory. The public [pipeline README proposal](../reproducibility/ordered/pipeline/README-proposed.md) is included here for review. Publication of the snapshot is a separate decision.
- Use the original target for the independent rerun. The [ordered refit](../reproducibility/ordered/) is separate and supplies the Draft 7.1 tables. Its verification package includes the code, original estimates and new results.

## Earlier scripts and results

Each script continues the step numbering of the pipeline in adeebnoor/NullDDI (`code/pipeline/`) and reads the frozen release `data/NullDDI_v1.0` there. The release is never modified; new fields and counts are written beside it, to [`../results/`](../results/).

| Step | Script | Review point | Output |
|---|---|---|---|
| 6c | `06c_ddinter_flattening_v1_2.py` | [#11](https://github.com/adeebnoor/NullDDI-revision/issues/11) DDInter as flattening | `results/v1_2_analyses/ddinter_flattening_v1_2.json` |
| 12d | `12d_nhanes_reverse_study_v1_2.py` | [#10](https://github.com/adeebnoor/NullDDI-revision/issues/10) NHANES by what is known of the other direction | `results/v1_2_analyses/nhanes/` |
| 20 | `20_figures_v1_2b.py` | Figures 3 and 4 | `drafts/v1.2-draft2/figures/` |
| 23 | `23_predictors_v1_2.py` (tests: `test_23_helpers.py`) | [#5](https://github.com/adeebnoor/NullDDI-revision/issues/5), [#6](https://github.com/adeebnoor/NullDDI-revision/issues/6) PK positives, drug-disjoint remedy; one run for all predictor numbers | `results/step23/` |
| 24 | `24_schema_fields_v1_2.py` | [#9](https://github.com/adeebnoor/NullDDI-revision/issues/9) measured analyte, evidence type, food state | `results/v1_2_analyses/nullddi_schema_fields_v1_2.csv` |
| 25a–c | `25a_label_facts_v1_2.py`, `25b_normal_use_rule_v1_2.py`, `25c_apply_normal_use_v1_2.py` (v1.2.1: `--expert` applies the pharmacist decisions) | [#4](https://github.com/adeebnoor/NullDDI-revision/issues/4) normal-use rule | `results/v1_2_analyses/normal_use_*` |
| 26 | `26_reverse_direction_screen_v1_2.py` | [#10](https://github.com/adeebnoor/NullDDI-revision/issues/10) text screen of both labels | `results/v1_2_analyses/reverse_direction_*` |
| 27a–b | `27a_reverse_context_v1_2.py`, `27b_reverse_direction_llm.py` | [#10](https://github.com/adeebnoor/NullDDI-revision/issues/10) classify the undocumented direction (gpt-oss-120b, two runs) | `results/v1_2_analyses/reverse_llm/` |
| 28 | `28_llm_evidence_four_way_v1_2.py` | [#7](https://github.com/adeebnoor/NullDDI-revision/issues/7) four-way answer, evidence arm | `results/step28/` |
| 29 | `29_study_design_llm_v1_2.py` | [#2](https://github.com/adeebnoor/NullDDI-revision/issues/2) follow-up; prepared, not run | `results/step29_prepared/` |
| 30 | `30_recall_pkddi_v1_2.py` | [#3](https://github.com/adeebnoor/NullDDI-revision/issues/3) recall against PK-DDI DB | `results/v1_2_analyses/recall_pkddi/` |
| 31 | `31_pharmacist_review_v1_2.py` | [#2](https://github.com/adeebnoor/NullDDI-revision/issues/2) agreement, adjudicated values, weighted estimates, rule against the pharmacists | `results/pharmacist_review/pharmacist_review_v1_2.json` |
| 2 (v1.3) | `02_extract_null_statements_v1_3.py` | [#3](https://github.com/adeebnoor/NullDDI-revision/issues/3) six added negation patterns; not used in v1.2 | `results/v1_3_extractor/` |
| | `build_docs_v1_2.py` | Word and PDF of the drafts | `drafts/v1.2-draft2/build/` |

Language-model steps (27b, 28) use OpenAI-compatible endpoints; keys are read from the environment and never stored. Their raw answers are kept in `results/`, so every reported figure can be recomputed with the scripts' `analyze` command without calling a model.

Licensed inputs (DDInter 2.0, PK-DDI DB) are read from local copies and are not redistributed; the scripts say where each is expected.

# Outputs behind the v1.2 numbers

Each folder holds the output of one analysis and a dated `RESULTS_*.md` that states what was run and what came out. Language-model folders also keep the raw answers of both runs, so the reported figures can be recomputed without calling a model.

| Folder | Review point | Key result | In the paper |
|---|---|---|---|
| [`pharmacist_review/`](pharmacist_review/) | [#2](https://github.com/adeebnoor/NullDDI-revision/issues/2), [#4](https://github.com/adeebnoor/NullDDI-revision/issues/4) | Two pharmacists plus a third adjudicating: condition material in 6.5% (3.2–9.8%); agreement κ 0.67 (direction) and 0.51 (condition); expert decisions on the co-author cases | Results; SI S16, Tables S16a–c |
| [`v1_2_analyses/recall_pkddi/`](v1_2_analyses/recall_pkddi/) | [#3](https://github.com/adeebnoor/NullDDI-revision/issues/3) | Recall 34% directional (333/971), 39% for the pair | Results; SI Table S2c |
| [`v1_2_analyses/`](v1_2_analyses/) `normal_use_*` | [#4](https://github.com/adeebnoor/NullDDI-revision/issues/4) | Restricted share 6.6–9.7% instead of 14.5% (with the expert decisions) | Results; SI S6, Table S6c |
| [`step23/`](step23/) | [#5](https://github.com/adeebnoor/NullDDI-revision/issues/5), [#6](https://github.com/adeebnoor/NullDDI-revision/issues/6) | PK positives: documented negatives called interactions 2–4 points more than random pairs of the same drugs; remedy holds for the pair split only | Fig. 4C–D; SI Tables S9a–c |
| [`step28/`](step28/) | [#7](https://github.com/adeebnoor/NullDDI-revision/issues/7) | With the record and a fourth answer: 93.3% of restrictions kept, 95.3% of undocumented directions declined | Fig. 4B; SI Table S8d |
| [`v1_2_analyses/`](v1_2_analyses/) `nullddi_schema_fields_v1_2.csv` | [#9](https://github.com/adeebnoor/NullDDI-revision/issues/9) | Measured analyte, evidence type, food state for all 1,032 statements | SI S14 |
| [`v1_2_analyses/reverse_llm/`](v1_2_analyses/reverse_llm/), `reverse_direction_*` | [#10](https://github.com/adeebnoor/NullDDI-revision/issues/10) | Of 760 one-direction pairs: 149 have a clinical result for the other direction, 512 none, 99 unresolved | Results; SI Tables S7b–c |
| [`v1_2_analyses/nhanes/`](v1_2_analyses/nhanes/) | [#10](https://github.com/adeebnoor/NullDDI-revision/issues/10) | 8.5 million US residents use a pair with no documented clinical study of the other direction | Fig. 3; SI Tables S7c–d |
| [`v1_2_analyses/`](v1_2_analyses/) `ddinter_flattening_v1_2.json` | [#11](https://github.com/adeebnoor/NullDDI-revision/issues/11) | 251 of 735 pairs listed; 248 flatten direction or dimension, 3 can conflict | Results; SI Table S10b |
| [`v1_3_extractor/`](v1_3_extractor/) | [#3](https://github.com/adeebnoor/NullDDI-revision/issues/3), next version | Six added patterns: coverage of missed statements 54% to 81% | Limitations; SI S2c |
| [`step29_prepared/`](step29_prepared/) | [#2](https://github.com/adeebnoor/NullDDI-revision/issues/2) follow-up | Prepared, not run | Not used |

`step28/_unused_gemini_free_attempt/` keeps the failed attempt to run Google's model (free tier refused the requests); it is not used in any figure.

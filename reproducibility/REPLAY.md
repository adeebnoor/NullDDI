# NullDDI | Release replay for issue 13

Private working copy for author review. Keep the published release read-only. Use a fresh working directory for outputs. The archived v1.2-rc1 scripts are unchanged. This bundle contains no DDInter downloads or PK-DDI workbook, reviewer worksheets, API credentials or payment-dependent stages.

Run the commands below inside the [restored kit](README.md).

## Quick start

Use Python 3.12. Run from this folder with an unmodified public release directory. Replace /path/to/NullDDI with the local path of the public project. CHECKSUMS.sha256 in reference/ pins all six release files. The offline reference replay uses the Python standard library.

```sh
export RELEASE=/path/to/NullDDI/data/NullDDI_v1.0
python replay.py "$RELEASE" results-04 --mode build
```

The release is [NullDDI v1.0 at cc28505](https://github.com/adeebnoor/NullDDI/tree/cc28505f5e47df9aa72e529256c3c6ddd3e301aa/data/NullDDI_v1.0). Download the original bytes. Git newline conversion can change checksums. The public pipeline supplies steps 02, 04, 05, 07 and 17. Step 23 is copied from the private review commit 919f451d82122e044607d816ba3f51916c44b18b. It reads step 17 and requires the other modules next to it. Copies are provided here so the originals need no editing.

The code checks the release against itself using the **published** nullddi_accepted_units.jsonl in both builds. The archived input accepted-unit hash belongs to a different serialization or file. It is intentionally not imposed on the published units. The full candidate file supplies only source metadata. The second build uses a projection independently recovered from the release. It verifies every occurrence against the archived candidate input first. It compares the complete pair CSV, all 1,104 builder records including evidence, grades, GMR values and FDA classification, and the archived builder output hash. Later condition and sensitivity fields are outside step 04.

### Exact input locations

| Purpose | Path relative to this folder |
|---|---|
| RxNorm vocabulary | data/raw/rxnorm/rxnorm_ingredients_IN_PIN_MIN_20261117.json |
| DailyMed crosswalk | data/raw/rxnorm/dailymed_rxnorm_mappings_20261117.zip |
| Clinical examples | data/raw/fda_ddi_tables/fda_ddi_clinical_examples_table_245rows_20261118.json |
| Development tables | data/raw/fda_ddi_tables/fda_ddi_table_development_20261118.json |
| Numeric table input | data/interim/v1_2/tables_v1_1/table_records.jsonl |
| Candidate source metadata | data/interim/v1_2/candidates.jsonl |
| Historical condition input | data/interim/v1_2/condition/nullddi_nulls_condition_llm.jsonl |
| Predictor structures | data/raw/wikidata/wikidata_rxnorm_smiles_atc_20261120.json |
| Step 30 identifier bridge | data/raw/wikidata/wikidata_drugbank_rxnorm_20261120.json |

Avoid extra files in the two raw directories and the separate DDInter directory. Step 23 hashes sorted filenames plus file bytes, including unused files. In particular, the allowed-partner JSON and the additional clinical-examples export from the working archive change those hashes. The supplied subsets follow the original step 23 manifest. The clinical table metadata gives 29 May 2026 and the development table gives 5 June 2023. Both were retrieved on 17 November UTC (18 November in Riyadh). The RxNav response records the 2 November 2026 version, API 3.1.357, retrieved 17 November UTC.

### Rebuild the numeric input independently

Install the pinned requirements. Use the original 14 ZIPs or the split archives in a separate local checkout of the private data archive at 16711d63ab079d99cb35e9735ee633776e2c9304. The manifest pins 17 November 2026. A current FDA label download may have different contents.

```sh
python -m pip install -r requirements.txt
python rebuild07.py /path/to/archived/files regenerated-07
```

This verifies every ZIP and invokes the original 07 v1.1 extractor. The target has 66,892 records. The 36,868-row file in the older tables/ directory has the same basename but different contents. Do not use it. Checksums and expected counts are in reference/. If digest checks fail, preserve the output separately and investigate before building.

### Source reconstruction

The evidence CSV has set_id, label_version, effective_time and section. Map label_version to version and use unit_id to obtain sentence_sha1, label_in_rxcuis and partner_in_rxcui from the accepted units. Preserve the order of repeated occurrences within a statement. Collapse repeated units across statements only after comparing their full provenance lists. There are 77,219 CSV rows, 74,126 builder occurrences and 3,750 distinct keys used by the builder. This projection is not the full 115,275-row candidate screen. The script also verifies that stripping four release-only fields from the published statements recovers the original condition-file checksum.

## Predictor and external sources

Obtain the eight [DDInter 2.0 CSVs](https://ddinter2.scbdd.com/download/) A, B, D, H, L, P, R and V under the provider terms. The archived record specifies November 2026 without a more precise build number. Use the exact filenames and digests in reference/DDINTER_NOT_STORED.tsv. The replay verifies the individual files and the six aggregate inputs before training. Use an otherwise empty folder. On macOS remove hidden files from a **working copy** if present.

```sh
export DD=/path/to/ddinter2
python replay.py "$RELEASE" sizes-pk --mode sizes --design pk --ddinter "$DD"
python replay.py "$RELEASE" sizes-si --mode sizes --design ddinter --ddinter "$DD"
python reaggregate.py
python test_sampling.py "$RELEASE" "$DD"
python replay.py "$RELEASE" fit-pk --mode predict --design pk --ddinter "$DD"
python replay.py "$RELEASE" fit-si --mode predict --design ddinter --ddinter "$DD"
```

The first two commands stop before training. The third recomputes published aggregate rates from the archived seed and fold records, independently of training. It cannot reconstruct individual predictions. The fourth checks sampling at two Python hash seeds. The last two commands train the models and can take hours on a CPU. Inspect step23.json in each fresh output directory. The launcher uses PYTHONHASHSEED=0 and single-threaded libraries as explicit replay settings. The original run did not record the Python hash seed in its result JSON. A different environment can change sampled controls and fitted results. A size match does not imply a prediction match.

[PK-DDI DB.xlsx](https://github.com/harryscpt/pk-ddip/blob/9764262f89a7057f0ed374b9940ecd3d51550f08/PK-DDI%20DB.xlsx) was obtained from harryscpt/pk-ddip on 20 November 2026 according to the original analysis report. The commit linked here pins the workbook checked for this audit. The historical report did not record a commit hash. The verification copy has SHA-256 471dba4e3f6fc925a323ebaf200a6983ed6c0ae4ae4a327bf3f1bc1693792707. Obtain it separately under the provider terms. It belongs to the overlap analysis and step 30 recall, outside the step 23 predictor inputs.

```sh
python compare_pk.py "/path/to/PK-DDI DB.xlsx" "$RELEASE"
```

This recomputes overlap only. It checks 4,277 rows, 3,373 with unique mapped ingredients, and 2,264 in-band mapped rows. See reference/PK-overlap.json. The full step 30 recall requires the historical source labels too. No external comparison data are redistributed. All author review materials await agreement before any deposit or public licensing.

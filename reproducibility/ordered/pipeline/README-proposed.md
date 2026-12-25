# NullDDI pipeline (code, MIT licence)

Run the numbered scripts from `pipeline/`. Several inputs are dated snapshots. The pipeline does not download every prerequisite. For the step 04 release check start with the published `data/NullDDI_v1.0/nullddi_accepted_units.jsonl`, the verified replay inputs and the manifest described in SI Tables S1 and S4 and section S13. Preserve a separate output directory.

- RxNorm uses `rxnorm_ingredients_IN_PIN_MIN_20261117.json` (RxNav IN, PIN and MIN, 2 November release). A current query to the endpoint will not recover the historical response. For step 07 and the step 23 directory digest also retain `dailymed_rxnorm_mappings_20261117.zip`.
- The FDA directory contains only `fda_ddi_clinical_examples_table_245rows_20261118.json` and `fda_ddi_table_development_20261118.json`. An additional HTML or JSON export in this directory changes the step 23 checksum.
- Step 04 needs the step 07 v1.1 output `tables_v1_1/table_records.jsonl` (66,892 records), even though the builder is numbered earlier. It also needs the candidate provenance. Join release evidence to accepted units by unit ID and preserve the order and multiplicity of occurrences within one statement. The audit program verifies the projection against the historical candidate file.
- Step 23 uses step 17 feature preparation and requires DDInter 2.0 from https://ddinter2.scbdd.com/download/, Wikidata structures, the released pair CSV and condition annotations. The workbook PK-DDI DB.xlsx (harryscpt/pk-ddip) belongs to the separate coverage and recall comparison in step 30. DDInter, PK-DDI DB and D3 must be obtained from their providers under the applicable terms.
- The replay materials include the verified historical file manifest. Use the deposited versions after release and check each digest before rerunning. A live provider response cannot establish historical identity.

### Restore the dated inputs

Place `fetch_inputs.py` beside `inputs.json` and run `python fetch_inputs.py /path/to/snapshot.zip new-directory`. An authorized HTTPS URL for the same ZIP also works. The program restores only the eight allowlisted files under a fresh data tree after checking sizes and SHA-256 digests. The source ZIP needs the exact paths in the manifest. Public deposit and its persistent URL are subject to a separate rights review. DDInter files must be obtained independently.

## Order
01 fetch openFDA labels → 02 extractor A (v1.2) → 03 extractor B (v1.2, batch API) → 07 numeric tables (v1.1) → 04 build dataset → 04b active moieties → 05 undocumented direction (v1.1) → 06b DDInter listing (v1.1) → 08/08a/08b EMA replication → 09b/09d language-model question → 10 D3 mechanisms → 12 NHANES (v1.2) → 13 conditions → 15 cross-vendor summary → 16a/16b adjudication → 17/18 earlier predictors → 19 evidence experiment → 21 release → 23 predictor evaluation → 30 external recall. Regenerate the figures after analysis..

## Keys
Language-model scripts read API keys from the environment at run time. No key is stored in any file.

## Requirements
Python ≥ 3.10; `pip install -r requirements.txt`.

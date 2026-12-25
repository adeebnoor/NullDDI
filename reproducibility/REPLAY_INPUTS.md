# Independent rerun · Issue 13

The [frozen target](https://github.com/adeebnoor/NullDDI-revision/tree/919f451d82122e044607d816ba3f51916c44b18b) remains unchanged. Use the public [v1.0 release at cc28505](https://github.com/adeebnoor/NullDDI/tree/cc28505f5e47df9aa72e529256c3c6ddd3e301aa/data/NullDDI_v1.0) as the source. Check out the private review files separately from any frozen worktree.

## Quick start

From the root of a clean checkout of this repository's main branch, use Python 3.12. The first command verifies and extracts the 13 binary parts into a fresh directory. The second check uses the released accepted units, using two paths to recover sentence provenance. A path to the unmodified public release is required.

```sh
python reproducibility/issue-13/unpack.py ../nullddi-replay
cd ../nullddi-replay
export RELEASE=/path/to/NullDDI/data/NullDDI_v1.0
python replay.py "$RELEASE" results-04 --mode build
```

If using a sparse checkout, include the entire `reproducibility/issue-13` directory. The kit requires no API key. Use the [full replay instructions](REPLAY.md) for the predictor and table checks. The archive SHA-256 is `73aefe4abe4f2f282b8437e046683966d4b449590ae215f67dff3914de09ffcf`. Each extracted file is also checked against the internal manifest.

| Requested input | Location in the restored kit |
|---|---|
| RxNorm ingredient snapshot | `data/raw/rxnorm/rxnorm_ingredients_IN_PIN_MIN_20261117.json` |
| FDA clinical examples and development tables | `data/raw/fda_ddi_tables/` with the two 18 November 2026 files |
| Step 07 numeric grades | `data/interim/v1_2/tables_v1_1/table_records.jsonl` with 66,892 rows. An older file with the same basename changes 11 grades. |
| Candidate provenance | `data/interim/v1_2/candidates.jsonl`. The alternative projection uses the release evidence CSV and accepted units. Join by unit ID and map label_version to version, preserving set_id, effective_time, section and repeated occurrences. |

The [provenance check](provenance.json) covers the 3,750 candidate keys used by the builder. [Both step 04 runs](step04.json) reproduced all 1,104 builder records and the 955-pair CSV. Later annotations are outside the builder comparison.

## Step 23 and external comparisons

Obtain the eight [DDInter 2.0 files](https://ddinter2.scbdd.com/download/) independently. The [November 2026 manifest](DDINTER_NOT_STORED.tsv) gives their filenames, sizes and SHA-256 values. Keep only the eight CSVs in the input directory. The PK-DDI DB workbook from [harryscpt/pk-ddip](https://github.com/harryscpt/pk-ddip) was retrieved on 20 November 2026 for overlap and step 30 recall. The original report did not record its commit. [REPLAY.md](REPLAY.md) identifies the exact workbook checked during this review.

Run the archived scripts first. Please retain the environment, Python hash seed and per-seed outputs for comparison. The [ordered reanalysis](../ordered/) is a separate follow-up and supplies the estimates in Draft 7.1. Its changes do not modify the frozen scripts.

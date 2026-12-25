# NullDDI | Step 23 review copy
21 December 2026 · Private · For reproducibility review for co-author review

## Which result to use

The exact step 23 code and historical estimates remain in the separate replay kit. The archive here contains copies of the two previous result files. The proposed paper uses the ordered reanalysis in expected/. Repeating the historic code with the same experiment seeds does not guarantee the same drug-matched controls or row order. The historical Python hash seed was not recorded. Do not replace the archived estimates in place.

To review the results without provider data, start with expected/archived_vs_ordered.csv. Rates are proportions, and the difference is ordered minus archived. For the two designs, inspect ordered-pk and ordered-ddinter in expected/. Each includes the five-seed estimates (results.json), iteration counts and warnings (fit_details.json), the pooled held-out counts by seed (seed_calls.csv), and a descriptive restriction to directional pairs (direction_sensitivity.csv). The latter holds the original controls fixed. expected/mlp_sensitivity.csv reports the supplemental iteration check. expected/recomputed.json records the independent recalculation of summaries and fold metrics.

Use Python 3.12 without optimization. Run the following from this directory.

```sh
python compare.py
```

The comparison uses the Python standard library. It recomputes summaries for both designs and checks the historical and current input hashes and sizes against one another. It regenerates the two comparison files in expected/. Run it on a clean copy if you intend to use the original manifest later.

## Replay with local inputs

The [private replay kit](../issue-13/) supplies the dated input files, their digests and the initial step 04 verification. Use its README for the original analysis. Obtain the released NullDDI data and the eight DDInter 2.0 CSVs separately. Do not place auxiliary files in the DDInter directory. The PK-DDI workbook is used in a separate analysis. No API, model provider or external download is needed once those inputs and Python packages are present.

For the ordered reanalysis, use a fresh copy of this directory on Linux with Python 3.12, Bash and g++. The run uses the versions in requirements.txt. The script is serial by default and can take several hours. Start the shell in the directory containing run.sh. Save the prior output before any repeat.

```sh
python -m pip install -r requirements.txt
bash run.sh /path/to/NullDDI_v1.0 /path/to/unpacked-replay-kit /path/to/ddinter2
```

The driver writes checkpoints and local analysis files under active/. It never modifies the replay kit or the input trees. Results are written to active/summaries. Keep cache, check, results and sensitivity120 private. Individual prediction arrays, protected provider datasets and compiled binaries are excluded here. The reference does not include trainable weights.

## Implementation checks

- The only source edits to the step 23 analysis are in pipeline/stable-order.patch. Step 17 is unchanged. A separate Python driver prepares samples and saves scores at each completed fit. The main design uses 1,590 positives. The supplementary design uses 30,000.
- The code uses 30 baseline model fits and 100 weighted fits. Each of the two designs has five seeds, five folds and three reported splits. The two drug holdouts have identical training rows, so we verify them and reuse the fitted model for the strict test subset. There are 150 evaluation records. No holdout restricts drugs in baseline training.
- The input ordering check compares two preparations under Python hash seeds 0 and 1. checksplits.py checks all 400 sample arrays, all feature matrices, training and evaluation separation, the scope of the drug holdouts, and test-set overlap. The controls are distinct samples and can overlap one another.
- Training uses single-threaded numerical libraries and fixed seeds. The boosting models use complete binary inputs. The main design uses scikit-learn with two bins. In the larger design the baseline at seed zero uses the same implementation. For the other seeds and all weighted fits in that design, fastbinary.py, binary.cpp and compact.py implement two-bin histogram accumulation and compact feature storage within scikit-learn 1.8.0. The implementation depends on this version. The bins field in fit_details.json records an internal implementation code. Code 2 means stock two bins and code 4 means compact two bins. The strict rows identify the model reused from the corresponding cold split.
- expected/numerical_checks.json compares the first baseline and first weighted strict evaluation per design to standard 255-bin fits. Some score arrays refer to repeated appearances of the same examples. These are implementation tests on selected fits. They are not proof of equality on all folds. To run an unaccelerated ordered analysis independently, use the step 23 code in active/code with the arguments in the replay kit. Its data preparation and aggregation match the ordered analysis.
- The MLP comparison at 120 iterations is a post hoc check using new fits with the same five seeds, architecture, training examples and early stopping. It does not replace the original 60-iteration analysis. The two designs use different positive sets and should be interpreted separately.
- Each archived run has 75 evaluation records. Each ordered run has another 75. A classification call is not a verified clinical alert or error. The seed comparisons describe variability under resampling.

## Supporting changes

The code/README patch and the historical input recovery utility are separate from the sampling change. The local ZIP path has been tested with the eight allowlisted files. The optional HTTPS path assumes a future, authorized archive. No deposit URL is claimed or configured here. Verify redistribution permissions and confirm the canonical namespace with the co-author before any release.

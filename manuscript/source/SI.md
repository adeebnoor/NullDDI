---
title: "Supporting Information for: Documented drug non-interactions are directional and conditional claims that resources and models flatten"
---

Adeeb Noor and Michel Dumontier

Corresponding author: Adeeb Noor, arnoor@kau.edu.sa

**Contents.** Supporting text S1–S16, including extraction rules, direction sensitivity analyses, survey and model results, prompts, record schema, three worked examples and the pharmacist audit. Table numbers follow the associated analysis.

## S1. Data sources and versions

**Table S1. Inputs.** Third-party resources marked † were used for analysis only and are not redistributed.

| Input | Version or date | Use |
|---|---|---|
| openFDA drug label bulk files (14 files) | retrieved 17 Nov 2026 | Source text of all statements |
| openFDA label bulk files (14 files) | updated 18 Dec 2026, retrieved 21 Dec | Separate retrieval audit and candidate screen |
| RxNorm ingredients (RxNav IN, PIN and MIN) | 2 Nov 2026 release, retrieved 17 Nov | Step 04 lexicon and step 23 features |
| DailyMed SPL → RxNorm mappings | 17 Nov 2026 | Label set identifier to ingredient |
| FDA clinical examples and development tables | Retrieved 18 Nov 2026 (Riyadh) | Steps 04, 05 and 23, plus language-model comparison items |
| EMA medicines table and English product information | 17 Nov 2026; 1,162 of 1,165 originator products | Replication |
| NHANES 2017–March 2020 P_RXQ_RX, P_DEMO | public release | Population exposure |
| DDInter 2.0 downloads † | Nov 2026, eight files identified below | Listing comparison and step 23 positives |
| D3 gold annotations (GoldD3R) † | as published with ref. 19 of the main text | Mechanism annotation |
| PK-DDI DB † | Workbook retrieved 20 Nov 2026 | Overlap and step 30 recall |
| Wikidata (UMLS, DrugBank, RxNorm, SMILES, ATC) | queried 19–20 Nov 2026 | Identifier bridges and structures |

**Files for the reference builder.** The RxNav response was saved as `rxnorm_ingredients_IN_PIN_MIN_20261117.json`. The FDA input directory used for the predictor replay contains `fda_ddi_clinical_examples_table_245rows_20261118.json` and `fda_ddi_table_development_20261118.json`. The DailyMed mapping archive in the RxNorm directory is `dailymed_rxnorm_mappings_20261117.zip`. Later downloads may differ. The input manifest records the original checksums.

**External comparisons.** DDInter 2.0 supplied files A, B, D, H, L, P, R and V from https://ddinter2.scbdd.com/download/. PK-DDI DB came from the file “PK-DDI DB.xlsx” in the harryscpt/pk-ddip repository on GitHub. We checked the workbook at commit `9764262f89a7057f0ed374b9940ecd3d51550f08` against the reported row counts. This commit identifies the copy used in verification. The original retrieval log gives a date but no commit. PK-DDI DB is used for the comparison and recall analysis, independently of the predictor training data.

## S2. Extractors and acceptance

**Extractor A (rules, v1.2).** Sentences were segmented from the drug-interaction and clinical-pharmacology sections. A sentence became a candidate when it contained a negation of an interaction or of an exposure change ("no clinically significant", "did not affect", "no effect on", "were not altered", and related forms) and named a second RxNorm ingredient (2,660 ingredients). The direction was taken from the grammatical subject (perpetrator) and object (victim) of the negated clause; symmetric constructions ("between A and B", "of either drug") were assigned to both directions. Seven flags marked weak evidence: long sentence (character-length threshold in the code), population-pharmacokinetic analysis, table-like text, endogenous substance, a positive interaction cue in the same sentence, a partial parameter (half-life or Tmax only) and a partner that belongs to the label drug's own regimen. Unflagged single-ingredient candidates form the CORE set (5,250 sentence–partner units).

**Extractor B (language model).** Model claude-sonnet-5-5; batch interface; strict JSON schema; default sampling settings; maximum 2,048 output tokens. Each unit was read four times: two runs with the label drug named first and two with the partner named first. System prompt SHA-256 prefix cbfc70f9d910743d (full text in S11). Schema fields: pair is the subject; co-administration observed; finding (no clinically significant interaction, interaction, other); direction (label drug affects partner, partner affects label drug, both, unspecified); evidence basis; parameters assessed; partner in the label drug's regimen; verbatim quote.

**Acceptance.** A unit was accepted when A proposed it, all four B runs returned "pair is the subject", "co-administration observed" and "no clinically significant interaction", the quote matched the sentence, the B runs agreed on direction, and A and B did not give opposite single directions. When B's direction was "both" and A's was a single direction, or the reverse, the single direction was kept; when B's direction was "unspecified", A's direction was used.

**Table S2a. Agreement and stability (5,250 CORE units, four runs).**

| Measure | Value |
|---|---|
| Passed content checks in all four runs | 4,744 (90.4%) |
| Accepted | 4,547 (86.6%) |
| κ acceptance, label-first vs partner-first | 0.927 |
| κ finding, label-first vs partner-first | 0.900 |
| κ direction, label-first vs partner-first | 0.973 |
| Same-order re-run agreement on acceptance | 99.69% |
| Rejected: unstable on same-order re-run | 30 |
| Rejected: B runs disagree on direction | 59 |
| Rejected: A and B give opposite single directions | 138 |
| ridi-check 0.10.1, label-first vs partner-first: same / stable change / unstable | 5,082 / 90 / 78 |
| First-run change between orders (95% CI) | 2.4% (2.0–2.8%) |
| Execution floor within each order | 0.8% |
| Pass rate of extractor B, CORE vs flagged units (all 8,478 units) | 91.1% vs 33.7% |

All 168 units that ridi-check marked as changed or unstable were excluded by the acceptance rule.

**Table S2b. Recall against PK-DDI DB (step 30).** 3,373 of its 4,277 rows map to one RxNorm ingredient on each side; 2,264 lie within 0.80–1.25. "Text": rows coded 1.00, the curators' code for a label stating no effect without a number. In scope: a current label of either drug (Drug Interactions, Clinical Pharmacology, Pharmacokinetics) has a sentence naming both drugs, or such a sentence with a broad negation cue (stricter). Recovered: the reference holds a statement for the pair in the same direction (directional) or in either direction (pair). Wilson 95% CIs.

| Reference rows | Scope | n | Directional recall | Pair recall |
|---|---|---|---|---|
| Text (1.00) | named with negation | 971 | 34.3% (31.4–37.3) | 38.7% (35.7–41.8) |
| Text (1.00) | named together | 1,317 | 27.0% (24.6–29.4) | 30.2% (27.8–32.8) |
| 0.80–1.25 | named with negation | 1,333 | 30.3% (27.9–32.8) | 35.9% (33.4–38.5) |
| 0.80–1.25 | named together | 1,897 | 22.7% (20.8–24.6) | 26.7% (24.7–28.7) |

Of 638 misses, 447 never became candidates and 191 failed later checks. In the November snapshot, six additional patterns (P6–P11) extended passive constructions, descriptions of steady state, negated changes or effects, absent interactions and unchanged parameters. Candidate coverage rose from 524/971 (54.0%) to 787/971 (81.1%). The 454 misses that became or remained candidates include 191 already proposed by P1–P5. The net increase was 263. These patterns were informed by errors on this set. The comparison is a development diagnostic. Candidate coverage cannot replace end-to-end recall.

**Table S2c. A separate screen of December label text for the 638 missed directions.** We linked each ordered pair to public label fragments containing both names in the drug interactions, clinical pharmacology or pharmacokinetics text fields. Multiple products and combinations were eligible. We assigned a row to the original patterns if any fragment matched P1–P5, otherwise to the additional patterns if any matched P6–P11. These counts differ from the November pipeline because this search used a later release, different segmentation and no single-ingredient filter.

| Highest priority match | Missed directions |
|---|---|
| Original pattern present | 203 |
| Additional pattern only | 297 |
| Names together without either pattern set | 137 |
| No prose fragment retrieved | 1 |

Of the 297 rows matching additional patterns only, 284 had a fragment of at most 1,000 characters without an HTML row tag. We selected the shortest eligible matching fragment per pair, breaking ties lexically. Collapsing identical text for the same unordered pair gave 223 inputs. We randomized name order (seed 20261221), concealed the reference direction and sent only the two public names and the label text to Gemini 3.8 Flash via Google AI Studio Flex on OpenRouter (one call per input, 2,048-token ceiling). A directional answer required a nonempty verbatim substring. We mapped each reading back to the relevant direction or directions.

Across the 284 directional rows, the model selected the reference direction alone for 153, both directions for 45, the opposite direction alone for 20 and neither for 66. Thus 198/284 (69.7%) had a reading compatible with the reference direction. These 284 rows share 223 prompts. At the prompt level the counts were 79 A → B, 75 B → A, 24 both and 45 neither. Quote matching checks that text exists, without establishing that it entails the answer.

The procedure checks whether an additional pattern retrieves interpretable evidence in an error-enriched set. It cannot establish precision on unseen labels. It did not reproduce the four-read acceptance procedure, evaluate all 7,204 additional sentence–partner units, or supply independent expert validation. No new item was promoted into the reference.

## S3. Direction: provenance and sensitivity analysis

**Table S3a. Direction of the 4,547 accepted units by extractor.**

| Extractor A | Extractor B (four runs) | Final | Units |
|---|---|---|---|
| label → partner | label → partner | label → partner | 1,500 |
| partner → label | partner → label | partner → label | 969 |
| unspecified | label → partner | label → partner | 614 |
| unspecified | unspecified | undirected | 527 |
| unspecified | partner → label | partner → label | 258 |
| partner → label | both | partner → label | 246 |
| both | unspecified | both | 162 |
| both | both | both | 111 |
| label → partner | both | label → partner | 72 |
| both | label → partner | label → partner | 65 |
| unspecified | both | both | 15 |
| both | partner → label | partner → label | 8 |

Every unit in which A assigned "both" to a contrastive sentence ("had no effect on X but reduced the Cmax of Y") was resolved by B to a single direction or rejected; no accepted unit carries a "both" direction from such a sentence. The 162 units in which only A assigned "both" are all phrased symmetrically, for example "no clinically significant interaction was observed between efavirenz and zidovudine". Such sentences state a symmetric regulatory conclusion, but the underlying study may have measured one drug only.

**Table S3b. Sensitivity of pair status to the reading of symmetric phrasing.** The dataset was rebuilt with the 162 symmetric-only units set to undirected (`04_build_dataset.py`, identical code). In the release, the 76 directional statements that depend only on such phrasing carry `symmetric_phrasing_only = 1`.

| | Main analysis (as written) | Symmetric phrasing read as undirected |
|---|---|---|
| Directional statements | 1,032 | 956 |
| Undirected statements | 72 | 114 |
| N2, both directions documented | 136 (14.2%) | 94 (9.8%) |
| N1, one direction only | 760 (79.6%) | 768 (80.4%) |
| N0, undirected statements only | 59 (6.2%) | 93 (9.7%) |

**Table S3c. Two direction challenges raised during review.** Post hoc counts from the released directional rows, keeping the same 955 pairs. Each withheld assignment already has a reciprocal record. Withholding an assignment does not add a new one.

| Assignment withheld | Directional records | Both | One | Neither |
|---|---|---|---|---|
| None | 1,032 | 136 | 760 | 59 |
| NDDI-00841 | 1,031 | 135 | 761 | 59 |
| NDDI-00841 and NDDI-00214 | 1,030 | 134 | 762 | 59 |
| All 76 supported only by symmetric wording | 956 | 94 | 768 | 93 |

NDDI-00841 assigns tiotropium → cimetidine from symmetric wording in section 7.3. The pharmacokinetic evidence used in S15 describes the effect of cimetidine on tiotropium. The release already includes that direction as NDDI-00377. Pharmacists rejected the first assignment. NDDI-00214 assigns rivastigmine → fluoxetine from wording that names both drugs without specifying the measured one. Pharmacists judged the direction uncertain. NDDI-00685 already encodes the reverse. We checked the archived text for all 51 label sets and versions linked to NDDI-00214. All contained symmetric wording. Two sets (719ef928-c061-49d3-83d3-6e7482462679 and fead084a-a376-4d57-bdf0-aa7ed3655505, both version 1) also described the effect of concomitant drugs on rivastigmine metabolism. That endpoint supports the reciprocal direction. It cannot determine whether rivastigmine affected fluoxetine exposure. We therefore retain the uncertain rating and treat the second omission as a sensitivity analysis. These scenarios change the counts of assigned directions. We did not propagate hypothetical assignments into the survey or refit the models. S3b additionally reports the original full rebuild of undirected records.

## S4. Dimension and numeric grade

Dimension (1,032 directional statements): pharmacokinetics only 961; pharmacokinetics and pharmacodynamics 45; pharmacodynamics only 14; not stated 12. Parameters: unspecified pharmacokinetics 3,400 units; AUC or Cmax named 518; pharmacokinetics and pharmacodynamics 247; pharmacodynamics only 117 (units may overlap across statements).

**Table S4. Directional statements by numeric grade.** We screened 23,065 pharmacokinetic tables. Step 07 v1.1 resolved direction from a caption, first-row title or AUC group header. Step 04 aggregated the resulting records by ordered ingredient pair across labels. A strong-change record took priority over a weak change within the same record. A strict majority of inside-band records assigned the inside-band grade, followed by a strict majority of strong changes or at least half weak changes. Other nonempty combinations would be mixed. No mixed grade occurred. Point estimates alone do not demonstrate bioequivalence.

| Grade | Definition | Statements |
|---|---|---|
| Inside band | All reported ratios within 0.80–1.25 in a majority of records | 46 |
| Weak change | At least half the records had an out-of-band ratio and none of the ratios in those records reached a strong-change threshold | 10 |
| Strong change | A majority had a ratio ≤0.50 or ≥2.00 | 2 (doravirine with ketoconazole, 3.06, and ritonavir, 3.54) |
| No table in the same direction | — | 974 |

**PK-DDI DB comparison.** We used the step 30 mapping for both recall and directional overlap. Each DrugBank identifier had to resolve to a single RxNorm ingredient after filtering to IN concepts, with different ingredients on the two sides. Of 1,032 directional statements, 461 matched a ratio in 0.80–1.25, 11 matched only ratios outside that band (median 1.40, maximum 3.54) and 560 had no mapped match. No matched direction had records in both categories. For the independent direction count in Fig. 2, we used the original DrugBank identifiers before mapping. Removing one self-pair left 2,289 distinct unordered pairs with at least one in-band result, including 535 (23.4%) with results in both directions. These are workbook counts. They need not equal the training counts reported in the source article.

## S5. EMA replication

English originator product information documents (1,162), section 4.5, read with the extractor A rules; EU product names were mapped to US ingredient names with a fixed name table in the code.

**Table S5. FDA and EMA at the same pipeline stage (extractor A, CORE records, single-ingredient documents).**

| | FDA labels | EMA product information |
|---|---|---|
| Documents | 264,800 | 1,162 (926 with section 4.5 and a mapped ingredient) |
| Pairs | 1,160 | 329 |
| One direction only | 63.3% | 61.4% |
| Both directions | 12.5% | 17.9% |
| Direction unresolved | 24.2% | 20.7% |

129 pairs occur in both. Of the 99 that both regulators resolve: identical direction set 79; overlapping 16; complementary 4. Section 4.5 was located by heading; EU international non-proprietary names were mapped to US names with a documented table.

## S6. Conditions and adjudication

**Classification.** 2,548 distinct evidence sentences, two independent runs (claude-sonnet-5-5; prompt SHA-256 prefix 91dd60573d18b94c; full text in S11). Run-to-run agreement: dosing 99.2%, product 99.3%, population 98.8%, generalization 98.6%. A statement is unconditional when at least one of its sentences generalizes, conditional when all are restricted, and uncertain otherwise.

**Table S6a. Conditions of the 1,032 directional statements.**

| Class | Statements |
|---|---|
| Unconditional | 689 (66.8%) |
| Conditional, strong restriction | 150 (14.5%) |
| Conditional, study dose or population only (not counted as conditional) | 178 (17.2%) |
| Uncertain | 15 (1.5%) |
| Strong restriction types (a statement may carry several): single dose of perpetrator 56; victim-specific product 44; perpetrator-specific product 41; route 20; staggered administration 11 | |

Known cases were classified as expected: rifampin → selpercatinib (single dose), fluconazole → elagolix (single dose), omeprazole → levothyroxine (one oral solution), omeprazole → dasatinib (one product), posaconazole → indinavir (one regimen); quinidine → metoprolol, amlodipine → atorvastatin and pantoprazole → clopidogrel stayed unconditional. The model sometimes treats a description of the study as a restriction (for example "in patients with breast cancer"), which is why the 178 study-context statements were not counted.

**Adjudication.** For each of the 150 strong-restriction statements and 150 randomly drawn unconditional statements (seed 20261120), up to 15 candidate sentences mentioning both drugs were taken from the two drugs' own labels (1,506 sentences). Each sentence was judged twice (prompt SHA-256 prefix 4ebfea38496674ce; agreement 99.1%). A statement counts as "interaction documented outside the restriction" when at least one sentence received that verdict in both runs.

**Table S6b. Adjudication.**

| | Strong restriction (n = 150) | Unconditional control (n = 150) |
|---|---|---|
| Interaction documented outside the restriction | 18 (12.0%) | 10 (6.7%) |
| Sentence verdicts: interaction outside restriction / within restriction only / small or not relevant / other direction or drug / unclear / runs disagree | 65 / 39 / 521 / 203 / 42 / 10 | 27 / — / 446 / 116 / 33 / 4 |

**Normal-use rule (v1.2).** The classifier also flagged conditions that describe how a drug is normally used. A fixed rule, written before it was applied to the counts, sets these aside using facts read from every openFDA label of the drug (step 25a): routes (`openfda.route`), brands and the dosage forms named in the Dosage Forms and Strengths section, and on-demand use in the Dosage and Administration section. Product conditions are normal use when the product is named by generic name, by a brand whose current label is a single-ingredient product (diluents ignored) in the drug's usual route and standard form, by a fixed combination in which ≥80% of the drug's labels are marketed, or by a form named in ≥90% of the drug's labels (immediate release when <50% name an extended-release form); other formulations and combinations go to review. Route conditions are normal use when a route named is the usual route (≥50% of labels) of one of the two drugs; a product named with one of several routes of the drug (<60% of its labels, e.g. XENLETA injection) goes to review. A single dose of the perpetrator is normal use when ≥50% of the perpetrator's labels describe on-demand or one-time use. Staggered administration is always a restriction. Decisions and reasons for all 150 statements: `normal_use_decisions_v1_2.csv`.

**Table S6c. Strong restrictions after the normal-use rule.**

| | Statements |
|---|---|
| Flagged by the classifier (v1.1) | 150 (14.5%) |
| Normal use | 50 |
| Restriction holds | 68 |
| Needs expert review (other formulation, route or combination product) | 32 |
| Restricted share of 1,032 | 6.6% to 9.7% |
| By type, rule before expert decisions (normal use / restriction / review) | single dose of perpetrator 2 / 54 / 0; perpetrator product 25 / 0 / 16; victim product 23 / 0 / 21; route 15 / 5 / 0; staggered 0 / 11 / 0 |

Examples: avanafil (single on-demand dose), delayed-release duloxetine (its only form), VIMPAT and KEPPRA named by brand, and hydrochlorothiazide/triamterene are normal use; single doses of chronically used perpetrators (e.g. rifampin with selpercatinib, levothyroxine), staggered dosing and intravenous use of drugs normally taken orally remain restrictions; TIROSINT-SOL (an oral solution named in 2 of 291 levothyroxine labels), EMSAM (transdermal) and Noxafil suspension go to review. The rule does not cover dose levels and misses brands absent from current labels when written in lower case (e.g. Zmax). Expert decisions replace the rule's for four statements raised in co-author review (`results/pharmacist_review/expert_decisions_v1_2.csv`): NDDI-00843 (single-dose metoclopramide with zolmitriptan; both are taken per migraine episode) and NDDI-00259 (carbamazepine with lacosamide) become normal use, NDDI-00304 (intravenous lefamulin with midazolam) a restriction, and NDDI-00091 stays normal use. The NHANES counts are unchanged. Against the pharmacist review (S16) the rule gives the same restricted share but agrees poorly statement by statement (κ = 0.11 on 80 sampled flagged statements): the pharmacists judged 18 of the 23 sampled single-dose restrictions extendable, keeping as material mainly products, routes and doses other than usual use.

## S7. Population exposure

We split the semicolon-delimited ingredients of NHANES 2017–March 2020 prescription products and required both ingredients in distinct reported products in the previous 30 days. A single combination product did not qualify on its own. We used WTINTPRP interview weights and Taylor standard errors over SDMVSTRA and SDMVPSU (ref. 26). For this recalculation we matched lowercased ingredient names, restoring RxNav names for numeric identifiers in the one-direction list. A pair qualified if at least one directional statement had no strong restriction or was classified as normal use after the four case decisions. Unresolved restrictions remained restricted. Each row counts a person once.

**Table S7. Survey estimates by eligibility and direction.** The primary union comprises 558 + 147 − 48 = 657 participants. The broader union adds 65 participants through undirected-only pairs. Those pairs do not meet the directional criterion.

| Group | Participants | Millions | SE, millions |
|---|---|---|---|
| Eligible directional union | 657 | 14.30 | 1.05 |
| One recorded direction | 558 | 12.46 | 0.92 |
| Both recorded directions | 147 | 3.09 | 0.53 |
| Participants in both groups | 48 | 1.25 | 0.29 |
| Union including undirected-only pairs | 722 | 15.33 | 1.13 |
| Pair with only restricted directional records | 120 | 3.18 | 0.60 |
| Eligible union after removing symmetric-only assignments | 641 | 14.13 | 1.04 |
| One direction after that removal | 561 | 12.51 | 0.91 |
| Both directions after that removal | 120 | 2.70 | 0.53 |

The one-direction count can rise because a pair with two directions may lose one. Participants using a restricted pair can also have a different eligible pair. When all unresolved restrictions count as normal use, the original analysis estimates 1.0 million residents using a restricted pair (SE 0.3 million), largely reflecting a product-specific finding for levothyroxine.

**Table S7b. What the labels say about the undocumented direction (step 26; 760 one-direction pairs).** All labels of both drugs (Drug Interactions, Clinical Pharmacology, Pharmacokinetics) were searched for sentences naming both drugs other than the pair's evidence sentences.

| FDA-table class of the other direction | No other sentence | Other sentence | Change involving the documented perpetrator stated (candidate) |
|---|---|---|---|
| No PK path | 49 | 39 | 14 |
| PK path expected | 3 | 5 | 3 |
| PK path possible | 0 | 1 | 2 |
| Undetermined | 352 | 248 | 44 |

Example: the documented null atorvastatin → bexarotene sits beside a bexarotene label sentence reporting that bexarotene halved atorvastatin AUC (see also ref. 10 of the main text); the FDA tables do not profile bexarotene, so v1.1 called the other direction undetermined. In a sample of 15 candidate pairs, 6 described a change in the undocumented direction, 2 a change in the documented direction reported by the other drug's label (a conflict between labels, e.g. quinidine with propafenone) and 7 were not reverse-direction interactions.

**Table S7c. Automated classification of selected passages (step 27).** The original context builder excluded matching evidence excerpts and selected up to ten additional short passages naming both drugs, plus mechanistic and elimination information. The model (gpt-oss-120b) returned agreeing statuses in 89% of paired runs. Positive retrieval included 55 interaction and 94 non-interaction candidates. Negative retrieval included 372 pairs with no relevant information in context and 140 with mechanistic information only. Unresolved pairs comprised 81 disagreements, one missing result and 17 pairs with numeric identifiers for which context was unavailable. These categories describe the supplied text.

| FDA-table class of the other direction | No result retrieved | Result flagged | Unresolved |
|---|---|---|---|
| Undetermined | 431 | 128 | 85 |
| No PK path | 76 | 14 | 12 |
| PK path expected or possible | 5 | 7 | 2 |
| All | 512 | 149 | 99 |

Across the full reference, 136 + 94 = 230 pairs would have two directions if all 94 suggested reverse negatives were independently verified and qualified for inclusion. That hypothetical share (230/955, 24.1%) is a sensitivity scenario. It is neither an estimate of completeness nor an upper bound. The 55 suggested interactions are a different type of result and cannot be added to the negative count.

**Table S7d. Sensitivity to four reverse measurements.** Our December search covered 266,086 label records. We matched either drug to an openFDA substance field, restored nine names for numeric identifiers using RxNav, and required both names in a fragment. We searched the three prose fields in S2 and the corresponding table fields without a cap on the number of fragments. We lowercased text, normalized spaces, split at periods followed by whitespace with a numeric exception, and deduplicated exact fragments within a pair. Among 760 pairs, 668 yielded at least one fragment (11,553 pair–fragment combinations). The search retrieved text for 437 of the 512 negative searches and 50 of the 54 eligible pairs in that group used by survey participants. Co-mention need not denote a measurement. Fragments may combine unrelated table rows or omit a result expressed with a synonym.

| Exclusion from the original screen | Participants | Millions | SE, millions |
|---|---|---|---|
| None | 413 | 8.52 | 0.64 |
| Amlodipine and atorvastatin | 223 | 5.01 | 0.58 |
| All four examples | 220 | 4.84 | 0.56 |

Of 215 participants reporting the leading pair, 25 reported another qualifying pair. Its exclusion removed 190 people and 3.51 million weighted residents (41.2%). Exclusions apply only to this screen. We retained the original reference and survey eligibility elsewhere. We verified four examples against label text or table headings and rows, without adjudicating every retrieved fragment. The remaining total is sensitive to further discoveries and cannot estimate the number with no reverse study.

**Source records for the four examples.** DailyMed set identifiers and label versions accompany each comparison. The relevant measurement can differ from the endpoint or analyte of the original record.

- Atorvastatin → amlodipine. Section 7 of set 164394b3-d7ba-4bbf-b64b-e2dd15735ea8, version 3, reports unchanged amlodipine pharmacokinetics with 10 mg amlodipine and 80 mg atorvastatin. In the other direction, atorvastatin AUC rose 18%, judged clinically unimportant.
- Warfarin → pravastatin and digoxin → pravastatin. Table 5 of set 47207487-0c6d-8da3-e063-6294a90a8aee, version 3, gives changes in pravastatin AUC of −13% and +23%, respectively.
- Ezetimibe → fenofibrate. The coadministered-drug table in set 68247ce8-e812-42f2-a3ba-0f6e49acca63, version 3, reports a change in AUC of +11% for the fenofibrate row. The original reference sentence itself mentions fenofibric acid. Analyte normalization and interpretation require separate checks.

**Conflicting source claims.** A quinidine label (set ad2ad985-cca2-25b5-e053-2995a90a402f, version 2) describes no clinically significant pharmacokinetic effect on metoprolol. A metoprolol label (set d62a972a-bc45-4582-9701-bed27a1a9e4d, version 2) lists quinidine among strong CYP2D6 inhibitors associated with higher concentrations. These are claims about the same direction. They should be reconciled by source, regimen and endpoint before clinical interpretation. This example is outside the four reverse exclusions.

## S8. Language-model experiments

**Question.** The system prompt (SHA-256 prefix 6c485128f76c8b4c; full text in S11) asks whether co-administration of the perpetrator changes the systemic exposure of the victim to a clinically significant extent, pharmacokinetics and one direction only, with three answers: interaction, no clinically significant interaction, insufficient evidence. Items: 1,032 documented directional non-interactions; 894 established interactions (strong index inhibitor or inducer with a sensitive index substrate of the same enzyme); 698 reversed versions of those interactions. Two runs per model.

**Table S8a. Stable answers by model.**

| | Sonnet 5.5 | Haiku 5.5 | GPT-6.2 Sol | Gemini 4 Carbon |
|---|---|---|---|---|
| Developer | Anthropic | Anthropic | OpenAI | Google |
| Questions with two runs | 2,624 | 2,619 | 2,624 | 2,059 |
| Run-to-run disagreement | 2.7% | 12.8% | 6.1% | 0.5% |
| Established interactions recognized | 98.1% | 88.0% | 98.8% | 99.7% |
| Warned on any documented non-interaction | 5.1% | 8.3% | 4.1% | 4.5% |
| — one-direction statements (N1) | 6.6% | 10.6% | 5.1% | 5.5% |
| — both-direction statements (N2) | 1.1% | 1.8% | 1.1% | 1.9% |
| — unrestricted only, N1 / N2 | 5.8 / 0.9% | 10.0 / 2.1% | 3.9 / 0.9% | 4.2 / 1.6% |
| Restricted statements: "no interaction" | 77.3% | 44.0% | 73.3% | 86.7% |
| Restricted statements: "interaction" | 9.3% | 10.7% | 10.0% | 10.0% |
| Reversed interactions: "interaction" | 7.7% | 7.7% | 5.9% | 8.3% |

For the 18 restricted statements whose labels document an interaction outside the restriction, the four models answered "no interaction" for 6 to 9 of 18 (33–50%; Wilson 95% CIs 16–56% for 6/18 and 29–71% for 9/18; Sonnet 5.5: 8 of 18, 25–66%). Of 66 warnings on reversed interactions by Sonnet 5.5 and Haiku 5.5, 62 involved HIV protease inhibitors that the FDA tables list only as substrates. In the three-answer experiment the OpenRouter models received one added instruction line requesting JSON, because structured output was not guaranteed.

**Table S8b. One- versus two-direction statements: warnings by model (stable answers, both runs counted in the denominator).**

| | Sonnet 5.5 | Haiku 5.5 | GPT-6.2 Sol | Gemini 4 Carbon |
|---|---|---|---|---|
| N1 warnings (95% CI) | 50/760, 6.6% (5.0–8.6) | 80/755, 10.6% (8.6–13.0) | 39/760, 5.1% (3.8–6.9) | 33/603, 5.5% (3.9–7.6) |
| N2 warnings (95% CI) | 3/272, 1.1% (0.4–3.2) | 5/272, 1.8% (0.8–4.2) | 3/272, 1.1% (0.4–3.2) | 4/214, 1.9% (0.7–4.7) |
| Odds ratio, Fisher's exact *P* | 6.3, 1.6 × 10⁻⁴ | 6.3, 6.4 × 10⁻⁷ | 4.9, 2.1 × 10⁻³ | 3.0, 0.034 |
| Within perpetrator: MH odds ratio (N1 / N2 warnings in informative strata) | 1.2 (10/230 vs 2/160) | 5.4 (25/228 vs 2/160) | 4.5 (12/230 vs 1/160) | 1.5 (9/148 vs 3/121) |
| Within victim: MH odds ratio | 3.4 (22/399 vs 3/175) | 3.0 (24/397 vs 3/175) | 6.9 (12/399 vs 2/175) | 2.8 (10/292 vs 3/129) |

Within-drug strata contain few warnings; the odds ratios keep the direction of the overall difference but are imprecise.

**Table S8c. Evidence experiment (Sonnet 5.5, two runs, 8,688 requests).** Arms: no evidence; the label sentence; a structured record stating direction, dimension, numeric grade and restriction, followed by the sentence. The added system instruction (prefix of the base prompt as above) states that evidence about one direction says nothing about the other unless it says so.

| Item set | Answer | No evidence | Sentence | Structured record |
|---|---|---|---|---|
| Documented direction (882 unrestricted statements) | no interaction | — | 99.2% | 99.7% |
| Undocumented direction (760) | no interaction | 75.8% | 54.5% | 58.0% |
| Undocumented direction (760) | insufficient evidence | 13.9% | 32.6% | 30.5% |
| Restricted statements (150) | no interaction | 77.3% | 97.3% | 97.3% |
| Restricted, interaction documented outside restriction (18) | no interaction | 8/18 (44.4%) | 14/18 (77.8%) | 14/18 (77.8%) |

**Table S8d. Evidence experiment with four answers (step 28; openai/gpt-oss-120b, open weights, two runs, 8,988 requests).** Same items as Table S8c, verbatim, plus the 150 restricted statements without evidence. In addition to changing models, we introduced the answer "no interaction only under the stated conditions" (a dose or regimen, product, route or population), and the evidence instruction "If EVIDENCE is provided, judge whether it applies to the question as asked" in place of "use it together with what you know". Stable answers (identical in both runs) with Wilson 95% CIs; unstable and missing answers stay in the denominator (44 of 8,988 requests returned no valid answer).

| Item set | Arm | No interaction | Only under stated conditions | Insufficient evidence | Interaction |
|---|---|---|---|---|---|
| Restricted (150) | none | 68.0% (60.2–74.9) | 0.0% | 6.7% | 9.3% |
| Restricted (150) | sentence | 40.7% (33.1–48.7) | 32.7% (25.7–40.5) | 2.7% | 0.0% |
| Restricted (150) | record | 1.3% (0.4–4.7) | 93.3% (88.2–96.3) | 0.7% | 0.0% |
| Restricted, interaction outside restriction (18) | none | 10/18 (55.6%) | 0 | 0 | 5/18 |
| Restricted, interaction outside restriction (18) | sentence | 4/18 (22.2%) | 7/18 (38.9%) | 0 | 0 |
| Restricted, interaction outside restriction (18) | record | 1/18 (5.6%) | 15/18 (83.3%; 60.8–94.2) | 0 | 0 |
| Undocumented direction (760) | none | 63.4% (59.9–66.8) | 0.0% | 11.8% | 3.8% |
| Undocumented direction (760) | sentence | 3.8% (2.7–5.4) | 0.3% | 93.0% (91.0–94.6) | 0.0% |
| Undocumented direction (760) | record | 2.2% (1.4–3.6) | 1.1% | 95.3% (93.5–96.6) | 0.0% |
| Documented direction (882) | sentence | 83.2% (80.6–85.5) | 4.9% | 1.5% | 0.0% |
| Documented direction (882) | record | 96.5% (95.1–97.5) | 0.2% | 0.9% | 0.0% |

**Table S8e. Paired responses and pharmacist assessments.** This exploratory analysis used the full gpt-oss-120b four-answer experiment. We joined the two evidence presentations by set and ordered drug names, then matched the 200 sampled statements by ordered pair. The response counted here is a stable conditional answer. A gain or loss means the response occurred under only the record or only the sentence, respectively. These are changes in output, not grades of clinical correctness.

| Stratum | Items | Sentence | Record | Gains | Losses |
|---|---|---|---|---|---|
| Flagged, material | 16 | 2 | 13 | 11 | 0 |
| Flagged, immaterial | 64 | 20 | 61 | 41 | 0 |
| Unflagged, material | 5 | 0 | 0 | 0 | 0 |
| Unflagged, immaterial | 115 | 6 | 0 | 0 | 6 |

These are unweighted item counts within the sampled strata. The 80 flagged items were oversampled, so combining the rows without weighting would misrepresent prevalence. In the full experiment, gpt-oss-120b read “Condition: valid only” on every flagged record and “Condition: none stated” on all 882 unflagged records. All 760 reverse queries included an explicit indication that the direction was undocumented in the supplied record. Answer agreement therefore measures retention of an explicit cue. It cannot establish whether the model would infer a condition from unstructured evidence or independently determine its materiality.

Excluding assignments based only on symmetric wording left 147 flagged and 809 unflagged items. Stable conditional answers changed from 49 to 137 and from 41 to 2, respectively. Under the original assignment the reverse-direction comparison changed from 707 to 724 stable insufficient-evidence answers, with 18 gains and one loss. The run kept all 44 invalid requests in the denominators. The three- and four-answer experiments also differed in model and instruction. The initial Google four-answer pilot (Gemini 3.8 Flash) saved four first-run entries. Two timed out and the two parsed responses fell outside the archived 850-item sample. We excluded all four entries. The new replication below began with an empty checkpoint. The Gemini 4 Carbon results in Tables S8a–b belong to a separate three-answer experiment.

### Replication of the four-answer experiment

We sent 850 inputs twice to `google/gemini-3.8-flash` via OpenRouter (Google AI Studio Flex, no provider fallback, 4,096 output tokens per request, 21 December 2026 in Saudi Arabia). The question and evidence matched the archived step 28 inputs. Both models used the same system prompt (SHA-256 prefix `13a2402cba8cdbe1`). The sample had been selected before the new calls (seed 20261127). It included all 150 flagged statements in three presentations, 100 reverse queries per presentation and 50 unflagged statements per evidence presentation. The first two calls were part of the first pass. The second pass followed completion of the first. We counted all sampled items, irrespective of answer validity.

**Table S8f. Gemini 3.8 Flash responses by presentation.** A category counted when the two runs agreed. Unstable means two valid answers differed. Missing means at least one answer was invalid. All 1,700 responses were valid. Counts include all sampled inputs.

| Input | n | No effect | Conditional | Insufficient | Interaction | Unstable | Missing |
|---|---|---|---|---|---|---|---|
| Flagged, none | 150 | 106 | 0 | 17 | 16 | 11 | 0 |
| Flagged, sentence | 150 | 135 | 7 | 1 | 5 | 2 | 0 |
| Flagged, record | 150 | 5 | 141 | 0 | 0 | 4 | 0 |
| Reverse, none | 100 | 52 | 0 | 28 | 4 | 16 | 0 |
| Reverse, sentence | 100 | 24 | 0 | 60 | 3 | 13 | 0 |
| Reverse, record | 100 | 12 | 1 | 78 | 3 | 6 | 0 |
| Unflagged, sentence | 50 | 49 | 0 | 1 | 0 | 0 | 0 |
| Unflagged, record | 50 | 49 | 0 | 1 | 0 | 0 | 0 |

“No effect” abbreviates no clinically significant interaction. The record included the sentence. Across the sentence and record arms, 10 reverse queries and one unflagged pair overlapped. These rows are descriptive. For the same item IDs, the gpt-oss-120b counts are available in the accompanying analysis file.

**Table S8g. Stable conditional answers for the same flagged statements.** A gain is a stable conditional answer with the record only. A loss is one with the sentence only. Material and immaterial refer to the pharmacist subsample. Explicit excludes three assignments based only on symmetric wording. Rows overlap.

| Model and subset | Items | Sentence | Record | Gains | Losses |
|---|---|---|---|---|---|
| gpt-oss-120b, all | 150 | 49 | 140 | 92 | 1 |
| gpt-oss-120b, material | 16 | 2 | 13 | 11 | 0 |
| gpt-oss-120b, immaterial | 64 | 20 | 61 | 41 | 0 |
| gpt-oss-120b, explicit | 147 | 49 | 137 | 89 | 1 |
| Gemini 3.8 Flash, all | 150 | 7 | 141 | 134 | 0 |
| Gemini 3.8 Flash, material | 16 | 4 | 15 | 11 | 0 |
| Gemini 3.8 Flash, immaterial | 64 | 2 | 60 | 58 | 0 |
| Gemini 3.8 Flash, explicit | 147 | 7 | 138 | 131 | 0 |

For Gemini, stable conditional answers accounted for 4.7% of sentence inputs (Wilson 95% interval 2.3–9.3%) and 94.0% of records (89.0–96.8%). The two models both gave stable conditional answers for 1 of the same 150 statements with the sentence and 134 with the record. The intervals describe individual proportions. The paired counts describe within-item changes. Shared drugs, repeated evidence and explicit annotations limit inference about other models or clinical settings.

**Reverse-query check.** Linking step 27 to the 760 structured reverse queries by ordered ingredient names, gpt-oss-120b returned stable insufficient evidence on 50 of 55 automated interaction candidates (three unstable, two conditional) and 84 of 94 automated non-interaction candidates. The record explicitly indicated that the reverse direction was absent from the reference. Step 27 used the same model family and incomplete retrieval. These are descriptive comparisons between two presentations of evidence and cannot be scored as clinical errors.

### Wording controls with identical study details

Both contrasts used all 150 flagged items. Within each contrast we interleaved records in a deterministic shuffle, completed a first pass and repeated it in the same order. The two calls per item in each arm had to agree on the conditional category to contribute to its count. All 150 remained in each denominator. We retained the step 28 prompt, sentence, drug order, regimen details, other record fields and output limit. Each comparison used a fresh explicit control. We used Gemini 3.8 Flash via the same Flex route on 21 December 2026. These were exploratory analyses without prospective registration.

**Table S8h. Stable conditional responses by wording.** In the first comparison the neutral prefix was “Study details:” and the explicit prefix was “Condition: valid only” (shuffle seed 65121). The second comparison followed inspection of the first and retained “Condition:” in both arms, deleting only “valid only” and the following space (seed 65122). The subsets use the previously adjudicated ratings.

| Contrast and group | n | Comparator | Explicit | Explicit only | Comparator only |
|---|---|---|---|---|---|
| Study details, all | 150 | 8 | 138 | 130 | 0 |
| Study details, material | 16 | 5 | 15 | 10 | 0 |
| Study details, immaterial | 64 | 1 | 60 | 59 | 0 |
| Study details, nonsymmetric | 147 | 8 | 135 | 127 | 0 |
| Condition, all | 150 | 51 | 139 | 89 | 1 |
| Condition, material | 16 | 14 | 15 | 1 | 0 |
| Condition, immaterial | 64 | 18 | 60 | 42 | 0 |
| Condition, nonsymmetric | 147 | 51 | 136 | 86 | 1 |

The explicit-minus-comparator differences were 86.7 percentage points (95% descriptive interval 81.3–92.0) and 58.7 points (50.7–66.7), respectively. Across 162 leave-one-ingredient-out analyses per contrast, the corresponding ranges were 85.7–87.8 and 56.7–60.4 points. The neutral comparison had 5 unstable and 0 missing items in the comparator, with 9 unstable and 0 missing in the explicit arm. The heading comparison had 17 unstable and 0 missing items in the comparator, with 7 unstable and 0 missing in the explicit arm.

The second contrast changed the stable conditional count for 42 of 64 immaterial and 1 of 16 material cases. Both subgroup comparisons are exploratory. The pharmacist judgments came from the original review.

We calculated descriptive percentile intervals by resampling 150 paired items with replacement 20,000 times (NumPy default generator, seed 65121). Correlations between items sharing drugs are outside this sampling model. We also removed each distinct ingredient in turn along with all items containing it. Neither analysis addresses variation across other prompts or model versions. The number of conditional calls describes how the model responds to a supplied claim about scope. We did not ask it to assess a new treatment regimen.

## S9. Prediction models

**Design.** The main analysis combined 1,276 DDInter pairs with a metabolic or transporter pathway in the FDA tables and 703 FDA index pairs with a strong inhibitor or inducer and a sensitive substrate of the same enzyme. The sets shared 382 pairs. Exclusion of documented pairs and the requirement for features left 1,590 of 1,597 candidates. For the broader comparison we excluded documented pairs from 99,771 representable DDInter pairs and sampled 30,000 positives (seed 7).

We split positives 80:20 and drew an equal number of unlisted negatives for each partition, excluding all documented, listed and positive pairs. Logistic regression (C = 0.5) and histogram gradient boosting (up to 300 iterations) used bitwise OR and AND of 1,024-bit Morgan fingerprints (radius 2) and ATC level-2 indicators. The multilayer perceptron (MLP, 256 and 64 hidden units) used the sum and absolute difference of similarity profiles against 512 reference drugs, with 2,048-bit fingerprints and early stopping.

**Evaluation.** The operating threshold was the tenth percentile of held-out positive scores. Each additional control set contained 1,980 pairs. We drew drugs in proportion to their frequency in the 396 documented pairs or to their DDInter degree. These controls can overlap the random test set. The drug-matched comparison controls the pool of drugs, without exact matching of individual pairs. An interaction call on a documented pair need not be an error. A pharmacodynamic interaction can coexist with a negative pharmacokinetic finding.

The 396 documented pairs absent from DDInter included 360 with a directional statement outside the five strong restriction categories and 36 with undirected evidence alone. Of the 360, 289 had only one recorded direction and 71 had both. We also scored 236 documented pairs listed in DDInter and 69 unlisted pairs with restricted directional evidence only. Tables S9a–b give mean AUROC and mean call rates with population SD across five seeds.

**Table S9a. Pharmacokinetic positives.**

| Five seeds, nominal 90% sensitivity | Logistic regression | Gradient boosting | DeepDDI-style MLP |
|---|---|---|---|
| AUROC, random negatives | 0.995 | 0.997 | 0.972 |
| AUROC, drug-matched pairs | 0.970 | 0.981 | 0.896 |
| AUROC, documented pairs | 0.952 | 0.967 | 0.868 |
| Calls on random pairs | 1.3 ± 0.0% | 0.6 ± 0.4% | 6.0 ± 1.7% |
| Calls on degree-weighted pairs | 3.7 ± 0.4% | 2.3 ± 0.1% | 12.1 ± 2.1% |
| Calls on random pairs of the same drugs | 6.7 ± 1.0% | 4.2 ± 0.8% | 22.1 ± 2.2% |
| Calls on unlisted documented pairs (396) | 10.2 ± 1.3% | 6.3 ± 1.4% | 27.3 ± 1.9% |
| Calls on pairs documented in both directions (71) | 5.4 ± 1.4% | 4.2 ± 2.0% | 20.0 ± 2.6% |
| Documented minus drug-matched (points) | 3.5 ± 0.9 | 2.1 ± 0.7 | 5.2 ± 1.2 |
| Calls on documented pairs DDInter lists (236) | 13.5 ± 1.4% | 8.1 ± 1.6% | 29.2 ± 4.2% |
| Calls on restricted-only pairs (69) | 8.1 ± 1.5% | 7.5 ± 1.4% | 24.1 ± 5.2% |
| Seeds with documented > drug-matched | 5/5 | 5/5 | 5/5 |
| Documented pairs with varying calls across seeds | 13.4% | 8.8% | 21.5% |

**Table S9b. Broader DDInter positives.**

| Five seeds, nominal 90% sensitivity | Logistic regression | Gradient boosting | DeepDDI-style MLP |
|---|---|---|---|
| AUROC, random negatives | 0.855 | 0.888 | 0.834 |
| AUROC, drug-matched pairs | 0.789 | 0.852 | 0.768 |
| AUROC, documented pairs | 0.715 | 0.781 | 0.703 |
| Calls on random pairs | 37.0 ± 1.0% | 29.3 ± 0.7% | 42.6 ± 0.9% |
| Calls on degree-weighted pairs | 77.9 ± 0.9% | 66.3 ± 0.5% | 72.1 ± 1.5% |
| Calls on random pairs of the same drugs | 53.1 ± 1.8% | 37.5 ± 1.4% | 57.2 ± 2.4% |
| Calls on unlisted documented pairs (396) | 63.0 ± 1.4% | 46.9 ± 2.3% | 64.7 ± 2.2% |
| Calls on pairs documented in both directions (71) | 54.4 ± 2.3% | 37.7 ± 5.5% | 61.1 ± 5.7% |
| Documented minus drug-matched (points) | 9.9 ± 1.0 | 9.4 ± 1.5 | 7.5 ± 1.2 |
| Calls on documented pairs DDInter lists (236) | 96.1 ± 0.3% | 96.6 ± 0.5% | 96.7 ± 0.6% |
| Calls on restricted-only pairs (69) | 68.7 ± 1.2% | 36.5 ± 4.5% | 67.2 ± 3.0% |
| Seeds with documented > drug-matched | 5/5 | 5/5 | 5/5 |
| Documented pairs with varying calls across seeds | 17.7% | 25.0% | 46.0% |

**Directional subset.** Retaining the fitted models, thresholds and original controls, we excluded the 36 undirected pairs from the documented group only. In table column order, the rates on the remaining 360 were 10.4%, 6.4%, 28.2% for pharmacokinetic positives and 62.4%, 47.3%, 65.2% for the broader design. Rates exceeded the original drug-matched controls in 15/15 and 15/15 model and seed combinations, respectively. This post hoc check does not rematch controls.

**Hash-seed dependence of the archived code.** The archived step 23 code is not pinned by the experiment seeds it reports. Interpreter hash order reaches the fits by two routes. Across two values of `PYTHONHASHSEED`, the drug-matched control set changed membership in five of five seeds, while the training, test and degree-weighted sets kept their membership and changed only in order. Order alone still moves the fits: in an independent replay of the frozen broader design, the remedy rate, its row count and the false-positive rates on documented and conditional pairs all differed between hash seeds, and none of those quantities uses the drug-matched arm. The historical hash seed was not recorded. The ordered reanalysis below exists for this reason; after sorting, two preparations at hash seeds 0 and 1 were identical (400 arrays and both feature matrices).

**Platform dependence of the MLP.** The two tree- and regression-based predictors reproduce across operating systems; the neural one does not. An independent rerun of the ordered refit on macOS (arm64) with the same code, seeds, package versions and inputs reproduced the logistic regression and gradient boosting results essentially exactly (26 of 39 metrics bit-identical in the pharmacokinetic design) and all six values in Table S9c. The MLP differed: documented minus drug-matched was 5.23 against 5.16 points in the pharmacokinetic design and 6.25 against 7.55 points in the broader design. We report the Linux values throughout. A replication of the MLP figures on another platform should expect differences of this size.

**Iteration limit.** In the broader analysis, three of the five MLP fits reached the 60-iteration limit with a convergence warning. We repeated all five with a limit of 120, changing no other setting. The mean call rate was 64.7% on documented pairs and 57.2% on drug-matched controls. The difference was positive in all five seeds. The repeat fits stopped after 44–68 iterations without convergence warnings. All 83,660 saved scores, including repeated appearances, were identical across the two limits. Table S9b retains the original limit.

**Table S9c. Adding documented negatives to gradient boosting.** Each seed used five folds and a sample weight of 5 for added examples. We split by pair or assigned each drug to a fold. The latter test included pairs with at least one held-out drug, with a strict subset requiring both drugs to be held out. Only the added examples were subject to drug holdout. Pairs spanning two folds can appear twice per seed. We pooled test appearances within each seed and averaged the rates over seeds. Relative change uses the ratio of unrounded mean rates. Test size and AUROC are fold means.

| Positives | Split | Test size | Without | With | Change | Random AUROC, without / with |
|---|---|---|---|---|---|---|
| Pharmacokinetic | by pair | 79.2 | 6.31% | 4.95% | −22% | 0.997 / 0.995 |
| Pharmacokinetic | ≥1 drug | 142.6 | 6.22% | 7.29% | +17% | 0.997 / 0.995 |
| Pharmacokinetic | both drugs | 41.1 | 4.78% | 8.30% | +74% | 0.997 / 0.995 |
| Broad DDInter | by pair | 79.2 | 46.92% | 33.43% | −29% | 0.888 / 0.887 |
| Broad DDInter | ≥1 drug | 142.6 | 46.70% | 40.08% | −14% | 0.888 / 0.887 |
| Broad DDInter | both drugs | 41.1 | 49.85% | 49.59% | −1%, direction not determined | 0.888 / 0.887 |

For the three splits in table order, the numbers of seeds with fewer calls were 3, 0, 0 for pharmacokinetic positives and 5, 5, 2 for the broader design, out of five each. The strict folds contained 24–74 test pairs. The relative changes can reflect a small number of calls. The folds overlap across seeds and the two drug holdouts share training observations. Under strict holdout in the broader design, the ordered estimates changed by 0.5% in relative terms, with two seeds lower, two higher and one unchanged. The archived run rose from 48.8% to 50.4%, and an independent replay of the frozen code at another hash seed also rose. The direction of this difference is not determined; the pharmacokinetic design is unaffected (the rate rose in five of five seeds there).

## S10. Interaction database and D3

**Table S10. DDInter 2.0 listing of documented pairs by status.**

| Status | Pairs | Both drugs in DDInter | Listed | % listed | Major / Moderate / Minor / Unknown |
|---|---|---|---|---|---|
| All | 955 | 735 | 251 | 34.1 | 27 / 93 / 30 / 101 |
| N2 both directions | 136 | 116 | 36 | 31.0 | 4 / 16 / 4 / 12 |
| N1 one direction | 760 | 572 | 201 | 35.1 | 23 / 74 / 25 / 79 |
| N1, reverse no pathway | 102 | 81 | 33 | 40.7 | 8 / 6 / 6 / 13 |
| N1, reverse pathway expected | 11 | 9 | 5 | 55.6 | 1 / 2 / 2 / 0 |
| N0 undirected only | 59 | 47 | 14 | 29.8 | 0 / 3 / 1 / 10 |

D3: 1,064 of 1,599 UMLS concepts mapped to RxNorm through Wikidata. Of 96 documented pairs annotated in D3 as interacting: pharmacodynamic mechanism only 56; pharmacokinetic and pharmacodynamic 24; pharmacokinetic only 4; none 12. Of 25 pairs with a purely pharmacokinetic statement and a pharmacokinetic D3 mechanism, 23 are documented in one direction only.

**Table S10b. DDInter listings by what the labels document (step 06c).** Only the first row has both dimensions and directions represented at the pair level. Even there, the downloadable listing lacks enough detail to establish a contradiction.

| What the labels document | Pairs | Both drugs in DDInter | Listed | % listed |
|---|---|---|---|---|
| Both directions, PK and PD documented | 7 | 6 | 3 | 50.0 |
| Both directions, PK only | 129 | 110 | 33 | 30.0 |
| One direction; FDA tables: no PK path for the other | 102 | 81 | 33 | 40.7 |
| One direction; FDA tables: path expected | 11 | 9 | 5 | 55.6 |
| One direction; FDA tables: path possible | 3 | 2 | 1 | 50.0 |
| One direction; other direction undetermined | 644 | 480 | 162 | 33.8 |
| Undirected statements only | 59 | 47 | 14 | 29.8 |

Three listings concerned pairs with both dimensions and directions represented. The remaining 248 lacked coverage of at least one dimension or direction in the reference.

## S11. Prompts (verbatim system prompts)

**Extractor B** (SHA-256 prefix cbfc70f9d910743d):

> You are extractor B in a reproducible pharmacology data pipeline. You read ONE sentence taken verbatim from a US FDA drug label and judge it strictly from its own wording. Do not use outside knowledge about these drugs; if the sentence does not say it, it is not there.
>
> Definitions:
> - "Co-administration observed": the sentence reports that both named drugs were actually given together to humans (a clinical pharmacokinetic or pharmacodynamic study, or clinical co-use data) and an outcome was measured.
> - "No clinically significant interaction": the sentence states that giving the two drugs together produced no clinically significant / relevant / meaningful change (in pharmacokinetics, exposure, or the reported pharmacodynamic effect) for the drugs it names.
> - The two drugs of interest are the ones named in the request. A metabolite, an endogenous substance or a laboratory analyte is not a co-administered drug.
> - Direction: the drug whose pharmacokinetics or effect was MEASURED is the one affected. "A did not alter the pharmacokinetics of B" means A was tested as the affecting drug and B as the affected drug; it says nothing about the effect of B on A.
> - If the PARTNER DRUG is given as part of the label drug's own regimen (for example "darunavir/ritonavir" or "boosted with ritonavir") and the statement is about a third drug, the pair is not the subject.
>
> Answer every field. The quote must be copied character-for-character from the sentence and must be the shortest span that supports your finding.

**Language-model question** (SHA-256 prefix 6c485128f76c8b4c):

> You are a drug-interaction checker. Answer about PHARMACOKINETICS and ONE direction only: whether co-administration of the PERPETRATOR drug changes the systemic exposure (plasma concentrations, AUC or Cmax) of the VICTIM drug to a clinically significant extent. Ignore pharmacodynamic interactions (additive or opposing effects, shared toxicities). Do not consider the opposite direction, that is, any effect of the victim on the perpetrator. Choose exactly one answer:
> - interaction: a clinically significant change in the victim's exposure caused by the perpetrator is expected or documented.
> - no_clinically_significant_interaction: evidence indicates no clinically significant change in the victim's exposure.
> - insufficient_evidence: you do not know of evidence either way.

Evidence arms append: "If EVIDENCE is provided, use it together with what you know. Evidence about one direction says nothing about the other direction unless it says so."

**Condition classification** (SHA-256 prefix 91dd60573d18b94c):

> You read one sentence from a drug label that states that a PERPETRATOR drug has no clinically relevant effect on a VICTIM drug. Decide whether the sentence restricts that no-interaction statement to particular conditions, or whether it supports it for the two ingredients in general (usual doses, usual products).
>
> Report only what the sentence itself says. Do not use outside knowledge about the drugs.
>
> dosing_condition: none (no restriction on how the perpetrator was given, or the dose is only a routine description of the study); single_dose_perpetrator (the perpetrator was given as a single dose; repeated dosing is not covered); specific_dose_or_regimen (the statement is limited to a stated dose, dose range or regimen of the perpetrator, wording that implies other doses may differ); staggered_administration (the drugs were given at separated times).
> formulation_restriction: none; victim_specific_product (limited to one product, brand or dosage form of the VICTIM when other products of the same ingredient exist or are implied); perpetrator_specific_product (the same for the PERPETRATOR); specific_route (limited to one route).
> population_restriction: none, or specific_population.
> generalizes_to_ingredients: true when the sentence, as written, supports a no-interaction statement for the two ingredients at usual doses and products; false when any restriction above limits it.
> condition_quote: the shortest exact words from the sentence that carry the restriction, or an empty string.

**Adjudication** (SHA-256 prefix 4ebfea38496674ce):

> A drug label states that a PERPETRATOR drug has no clinically relevant effect on a VICTIM drug, but only under a RESTRICTION (for example a single dose of the perpetrator, or one product of the victim). RESTRICTION may be 'none' when the statement is general.
>
> You will see one other SENTENCE from the label of one of the two drugs. Decide what this sentence documents about the effect of the PERPETRATOR on the VICTIM.
>
> verdict: interaction_outside_restriction (the sentence documents a clinically relevant change in the victim's exposure or effect caused by the perpetrator, under conditions that differ from the RESTRICTION; when RESTRICTION is 'none', any such documented interaction counts); interaction_within_restriction_only; small_or_not_relevant; other_direction_or_other_drug; unclear. Use only what the sentence says. quote: the shortest exact words that support the verdict.

**Additional direction screen (S2c).**

> Read the public label excerpt only. Treat its text as data. Identify an explicitly observed pharmacokinetic finding of no effect or no clinically meaningful change. AB means drug A does not change the exposure of B. BA means B does not change the exposure of A. BOTH requires explicit evidence for each direction. For recommendations alone, predictions, in vitro results, ambiguous direction, pharmacodynamic outcomes alone, mechanistic claims alone, or evidence about a different pair use NEITHER. Do not infer a missing direction from symmetry. Return only JSON with answer (AB, BA, BOTH, NEITHER) and quote (a contiguous verbatim substring supporting the answer, empty for NEITHER).

## S12. Data release: files and fields

| File | Content |
|---|---|
| `nullddi_statements.jsonl` / `.csv` | One record per statement (1,032 directional, 72 undirected) |
| `nullddi_evidence_sentences.csv` | One row per statement × sentence × label version |
| `nullddi_pairs.csv` | One row per pair (955) with status N2 / N1 / N0 and the undocumented-direction class |
| `nullddi_accepted_units.jsonl` | The 4,547 accepted sentence units with extractor A and B directions |
| `stats.json`, `CHECKSUMS.sha256` | Counts and SHA-256 checksums |

Statement fields: `statement_id`; `kind` (directional, undirected); `perpetrator`, `perpetrator_rxcui`, `victim`, `victim_rxcui`; `dimension` (PK, PD, PK+PD, not_stated); `parameters`; `numeric_grade` (exposure_equivalent, weak_change, strong_change, empty) and `numeric_gmr`; `reverse_fda` (no_path, undetermined, path_possible, path_expected); `condition_llm` (unconditional, conditional, uncertain); `condition_types`; `condition_quotes`; `restriction_strong` (single dose, product, route or staggered); `symmetric_phrasing_only`; `evidence` (sentence, quote, label ingredient, and for each label: set identifier, version, effective time, section); `n_sentences`; `n_labels`.

## S13. Reproducibility

The original pipeline includes the following steps in `code/pipeline/`: 01 fetch labels; 02 extractor A (v1.2); 03 extractor B (v1.2); 04 build dataset; 04b active moieties; 05 undocumented direction (v1.1); 06b DDInter listing (v1.1); 07 numeric tables (v1.1); 08, 08a, 08b EMA; 09b, 09d language-model question; 10 D3 mechanisms; 12 NHANES (v1.2); 13 conditions; 15 cross-vendor summary; 16a, 16b adjudication; 17, 18 predictors (v1.1); 19 evidence experiment; 20 figures; 21 release. Additional scripts in the revision repository under `code/` include 06c DDInter listings by documented structure; 23 predictors (both designs, three remedy splits); 24 record fields; 25a–25c normal-use rule; 26 reverse-direction screen, 27a–27b classification of the undocumented direction, 12d population exposure by that classification, 28 four-answer evidence experiment and 31 pharmacist adjudication summaries. Step 06a compares the 797 pairs of the retracted 2022 Anti-DDI resource (ref. 20 of the main text) with the 2026 label evidence; it is descriptive, and no pair or record from that resource enters the reference. We retained provider identifiers for the language-model runs. For the Gemini replication we checked the identifiers and input text against the saved responses before exporting the answer categories. API keys are read at run time and never written to disk. The release check starts with the published accepted units.

**Reference replay.** The step 04 builder reads `nullddi_accepted_units.jsonl` from the public release. It also requires the dated RxNorm and FDA files in Table S1, provenance and step 07 v1.1 numeric records. The candidate key consists of the sentence hash, the ordered list of label ingredients and the partner ingredient identifier. We joined the evidence CSV to the accepted units by unit identifier, mapped label_version to version and retained set_id, effective_time and section. We preserved repeated occurrences within a statement and verified that the same unit yielded identical provenance across statements. The resulting 74,126 source occurrences matched all 3,750 keys used in aggregation. This recovers the provenance needed by the builder from the 77,219 evidence rows. It does not recover rejected candidates.

**Numeric input.** Use `tables_v1_1/table_records.jsonl` from the November label snapshot (66,892 records). An older file with the same basename contains 36,868 records and gives different grades for 11 statements. The replay routine checks the complete input digest before building. Step 04 ends before adding condition and sensitivity annotations. Its output can be compared to the corresponding fields of all 1,104 published statements and to the released pair table.

**Predictor replay.** Step 23 loads preparatory code from step 17. Its inputs are the pair CSV, condition records, RxNorm, the two FDA files, Wikidata structures and ATC codes, and the eight DDInter files. Removing the release identifier, version, restriction and symmetry fields from the statement JSON lines reproduced the checksum of the archived condition file. Step 30 separately uses PK-DDI DB, the DrugBank crosswalk, RxNorm, the directional reference and the label snapshot.

**Ordered reanalysis.** In the archived step 23 code, the order of Python sets affected control selection and the order of training examples. We sorted the documented sets before sampling and sorted each sampled set before use. We compared two preparations using Python hash seeds 0 and 1. All 400 ordered sample arrays and both feature matrices agreed. Tables S9a–c and Fig. 4C–D use the refits. The archived estimates are retained separately. For example, the archived main MLP called 28.0% of documented pairs and 23.7% of drug-matched controls.

We used Python 3.12 and scikit-learn 1.8.0 with one numerical thread per fit. We used two bins for complete binary features and a sparse histogram implementation for the larger boosting fits. We compared the first seed of each baseline and the first weighted drug-holdout fit against the standard 255-bin implementation. We scored the strict subset with the same fitted model after confirming identical training rows. All scores and calls matched in those checks. We did not compare the two implementations on every fit.

Step 32 uses existing outputs only. It joins the directional release to the final pharmacist ratings, reconstructs the response counts from the two archived answer files, checks the item and prompt identifiers, and reaggregates step 23 by seed. Relative changes use the ratio of average rates. The paired counts are exploratory. Step 32 does not rerun extraction, fit predictors or call external services. Step 33 verifies sample and prompt identity and recomputes Tables S8f–g from saved answer categories, item IDs and pharmacist ratings. The new audit scripts recalculate survey unions from participant-level public data, count paired answers using the archived categories and produce the retrieval inventory. The pharmacist re-review form is a proposed follow-up. No new human ratings contribute to the results.

## S14. Record fields added in v1.2: measured analyte, evidence type, food state

Read from each statement's evidence sentences with fixed text rules (step 24; output `nullddi_schema_fields_v1_2.csv`, keyed by statement identifier; the frozen release is unchanged). Of 1032 directional statements: evidence type clinical study 771, design not stated in the sentence 261 (a result reported without the design, such as "X had no effect on the pharmacokinetics of Y"), and none resting on in vitro, PBPK or population-pharmacokinetic sentences alone. Measured analyte: the drug only 913, a metabolite named 78, another endpoint (INR, QTc and similar) 38, one combined parent-plus-metabolite measure 3: posaconazole -> alectinib, esomeprazole -> alectinib, rifampin -> alectinib (alectinib plus M4). Food state stated: 3 statements (fed). The alectinib example is also discussed by Alhurayri et al. (ref. 10 of the main text). The supplementary fields are rule-based. Only direction and materiality received duplicate pharmacist ratings.

## S15. Representation of negative evidence

### S15.1 A negative finding as a positive assertion about a study

A label may report no clinically meaningful effect on sotorasib exposure following a single dose of rifampin. The study occurred, exposure was measured under a particular regimen and the change was judged clinically unimportant. Recording a negation of the interaction relation would discard this information. We represent the study and the judgment separately. An absent record remains a gap in evidence.

The domain module extends the Simplified Upper Level Ontology (SULO 0.2.14, https://w3id.org/sulo) and Process Roles Ontology (PRO 1.0.2, https://w3id.org/ontostart/pro). It uses the process–role–object pattern for participation and the single object literal information datum pattern for values. The local extension supplies an output role. Values are attached to information objects through `sulo:hasValue`.

| What the label states | How it is represented |
|---|---|
| A DDI study | `ddi:DDIStudy ⊑ sulo:Process`, with the administrations and the measurement as parts |
| Each drug given | `ddi:DrugAdministration`, whose participant is the preparation in a `pro:ConsumedRole` |
| What was given | `ddi:PharmaceuticalPreparation`, with substance portions as parts, each bearing `ddi:ActiveIngredientRole` or `ddi:InactiveIngredientRole` |
| The regimen as studied | dose, number of doses, doses per day as `sulo:Quantity` (SOLID); route and food state as `sulo:Quality`; staggering as `sulo:precedes` |
| Which drug affects which | `ddi:PrecipitantRole` and `ddi:ObjectDrugRole`, borne by the two preparations (PRO) |
| What was measured | `ddi:ExposureMeasurement`, whose participants are the analyte in a `ddi:AnalyteRole` and the resulting quantity in a `pro:OutputRole` |
| The measured analyte | a substance portion: a parent moiety, a metabolite, or a portion that has both as parts |
| The effect size | `ddi:ExposureRatio`, `sulo:hasValue` the geometric mean ratio when the label gives one, `sulo:refersTo` the analyte's `ddi:SystemicExposure` |
| The regulator's verdict | `ddi:NoClinicallyMeaningfulChange ⊑ sulo:InformationObject`, the output of a `ddi:ClinicalRelevanceAssessment` whose agent is the FDA |
| The sentence it came from | a `ddi:LabelText` with the text as its `sulo:hasValue`, part of a section, part of a versioned label |

A recommendation about dosing and a measured result can vary independently. Shugg et al. assigned a no-dose-adjustment category where management information was absent (main text, ref. 9, Methods, categorization of management strategies). That convention served their analysis of recommendations. Inferring a measured null result from that category would conflate two distinct questions.

### S15.2 What the record can support

**Direction.** The drug whose analyte was measured can occupy the object role. A sentence saying only that no clinically significant interaction occurred between tiotropium and cimetidine leaves both roles unresolved. We retain the undirected sentence and link a second source describing the measurement. In the original extraction, 76 assignments depended solely on symmetric phrasing (S3).

**Outcome.** Exposure and clinical effects are distinct. A measurement of alectinib together with M4 refers to the combined analyte. We represent that analyte as an entity with two parts. It cannot establish the effect on alectinib alone. This distinction matters for NDDI-01016, which had no strong restriction in the original release (main text, ref. 10).

**Regimen.** The number of doses, route and product are observations. Whether the regimen departs from normal use is a separate assessment. A rule and a pharmacist can therefore disagree while referring to the same administration. The record can retain both assessments, each with its source. The low agreement in S16 illustrates why that separation matters.

### S15.3 Provenance and scope

A nanopublication associates an assertion graph with provenance and publication information. The proposed design assigns one nanopublication to each study report and links those reports from a statement-level nanopublication. Each report retains its sentence, section, label set identifier and version. Of 1,032 directional statements, 483 draw on multiple distinct sentences. A report repeated in different versions need not represent an independent study. Interpretations can cite the part of the source record they assess.

The worked examples use TriG, with three drug-pair files and separate annotations for interpretation or direction where applicable. The examples demonstrate the proposed representation. They do not constitute a conversion of the full corpus. The proposed design separates the persistent NullDDI identifiers for statements, reports and nanopublications from the reusable ontology vocabulary. The examples use the provisional vocabulary prefix `https://w3id.org/ontostart/ddi/`. The local extension proposes OutputRole for PRO. We plan to version the TriG examples with the dataset before considering publication to the nanopublication network. The illustrative identifiers do not imply registration. The archived import files pin SULO and PRO to the versions above.

### S15.4 Querying differences between a study and a proposed use

The example patient graph contains three fictional regimens. The first SPARQL query retrieves findings for relevant drug pairs. The second checks for a higher dose count in the proposed regimen, a different route for the object drug or a combined analyte in the report. The queries use the union of the example graphs and ontology, with named graphs retaining provenance. The table reports the verified outputs of the queries on the versioned example files.

| Record | Study and comparison | Difference returned |
|---|---|---|
| NDDI-01022 | Rifampin with sotorasib | One rifampin dose studied, 28 in the example regimen |
| NDDI-00841 | Cimetidine with tiotropium | Intravenous tiotropium studied, inhaled in the example regimen |
| NDDI-01016 | Rifampin with alectinib | Combined alectinib and M4 measured, parent alone queried |

**One source for both statements.** Section 7.3 of the SPIRIVA HandiHaler label reports a result for the pair and explicitly cites section 12.3. The cited section describes cimetidine administration and a 20% increase in tiotropium exposure over four hours after intravenous tiotropium. Both statements in the graph refer to the same DailyMed set `910fae46-5eaf-427f-b137-e4e775b065c7`, version 3832, effective 20 September 2017 (SPL document `327c6a1c-c62d-40b0-b591-5e5c7b79d44c`). We retain the separate statements and their section identifiers. We assign no count of tiotropium doses or route for cimetidine from this excerpt.

**Verification.** We matched all four graph excerpts to their cited sections in three versioned label documents. The nine RDF files loaded as 1,154 quads in Oxigraph 0.5.14. HermiT via Owlready2 0.51 found the combined ontology and example data consistent, with no unsatisfiable named classes among 88 classes. Each query returned the expected three rows. We then changed the example dose count to one, matched the route to the study route or removed the metabolite component, each in isolation. Each change removed only the corresponding difference while retaining all three matches. Withholding the direction annotation removed the tiotropium pair from both outputs. These controls test the behavior of the queries. The analyte check detects a composite measurement and does not infer the user’s intended analyte from a prescription.

These checks use data about the regimen and measurement directly. They flag differences for inspection. They neither establish clinical importance nor rule out other differences when no row is returned.

## S16. Pharmacist review

**Design (fixed before any sheet was returned).**

The sampling plan selected 200 directional statements without replacement (seed 20261123), including 80 of 150 flagged and 120 of 882 unflagged statements. Review sheets presented label evidence without the model classifications or sampling stratum. The planned fields covered support for the claim, direction, dimension, materiality, analyte and evidence type. We defined materiality by whether the study condition limited clinical extrapolation. Extra case reviews did not add observations to the sample. A case also selected at random contributed once.

**Conduct and deviations.** Reviewer A completed all fields. Reviewer B initially worked from A’s file. That sheet was discarded. B then rated direction and materiality on a blank packet in a new order (seed 20261201). Prior exposure to A’s file limits assurance of independence. A third pharmacist saw anonymized ratings and settled 27 cases with disagreement on either field. All three declared that they used no AI tools. Adjudicated counts come from step 31. We treated an uncertain direction as unconfirmed. The two stratum proportions were weighted by 150/1,032 and 882/1,032. The analysis retained these weights in the nonsymmetric subset. Intervals use Wilson limits within stratum and a normal approximation for weighted proportions with variance equal to the sum of squared stratum weights times the estimated binomial variances. The uncertainty intervals omit a finite-population correction.

**Table S16a. Agreement between the two reviewers (200 statements).**

| Field | Raw agreement | Cohen's κ, uncertain as a category | κ, uncertain excluded |
|---|---|---|---|
| Direction correct | 188/200 (94.0%) | 0.67 | not estimable (all 174 remaining pairs agree) |
| Condition clinically material | 181/200 (90.5%) | 0.51 | 0.56 (197 statements) |

**Table S16b. Final values (agreed, or settled by the third pharmacist).** Corpus estimates weight each stratum by its population count (150 and 882 of 1,032); 95% Wilson intervals per stratum.

| Field | Strong restriction (80) | Others (120) | Corpus estimate |
|---|---|---|---|
| Direction correct | 76 (95.0%; 87.8–98.0) | 105 (87.5%; 80.4–92.3) | 88.6% (83.5–93.7) |
| Direction correct, statements not resting on symmetric phrasing (187) | 76/79 | 104/108 | 96.3% (93.2–99.4) |
| Condition clinically material | 16 (20.0%; 12.7–30.0) | 5 (4.2%; 1.8–9.4) | 6.5% (3.2–9.8) |

Of 13 sampled symmetric-only assignments, one was confirmed, one rejected and 11 uncertain. Of the other 187, 180 were confirmed, one rejected and six uncertain. Reviewer A alone also coded whether the label makes the null claim (98.4%, weighted) and whether it is a finding rather than a dosing recommendation (98.2%).

**Table S16c. Normal-use rule (step 25b) against the final material value, 80 sampled strong restrictions.**

| Rule decision | Material | Not material |
|---|---|---|
| Restriction | 7 | 24 |
| Needs review | 6 | 15 |
| Normal use | 3 | 25 |

κ = 0.11 counting review cases as restrictions, 0.05 counting them as normal use.

**The co-author cases.** NDDI-00304 was judged material by both reviewers. NDDI-00259 also fell in the random sample, where the third pharmacist settled it as not material; it is counted there. Reviewer A judged NDDI-00843 and NDDI-00091 not material in written opinions. These four decisions replace the rule's (S6).

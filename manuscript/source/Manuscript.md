---
title: "Documented drug non-interactions are directional and conditional claims that resources and models flatten"
---

**Authors:** Adeeb Noor^a,1^ and Michel Dumontier^b^

^a^ Department of Information Technology, Faculty of Computing and Information Technology, King Abdulaziz University, Jeddah, Saudi Arabia. ^b^ Institute of Data Science, Faculty of Science and Engineering, Maastricht University, Maastricht, The Netherlands.

^1^ To whom correspondence should be addressed. Email: arnoor@kau.edu.sa. ORCID: A.N. 0000-0002-8251-1853; M.D. 0000-0003-4727-9435.

**Classification:** Biological Sciences — Medical Sciences; Physical Sciences — Computer Sciences.

**Keywords:** negative knowledge; drug–drug interactions; drug labels; machine learning; language models

**Author contributions:** A.N. and M.D. developed the research question during A.N.'s doctoral work. A.N. designed the study, developed the extraction and analysis software, conducted the analyses and wrote the first draft. M.D. developed the knowledge representation and worked examples, wrote the corresponding software and supporting section, and contributed to revision of the manuscript.

**Competing interest statement:** The authors declare no competing interest.

## Abstract

A negative result describes what investigators measured under particular conditions. Reusing it requires deciding which conditions matter. We examined this distinction in 264,800 US drug labels. Of 955 drug pairs in a sentence-linked reference, 14.2% had negative findings recorded in both directions. Directional recall against an independently curated reference was 34.3%. A separate search recovered reverse measurements for four pairs that an earlier screen had missed. We then tested how language models used study conditions. On 150 flagged statements, stable conditional responses rose from 49 to 140 for gpt-oss-120b and from 7 to 141 for Gemini 3.8 Flash when an explicit interpretation accompanied the source sentence. In a matched experiment, we retained the same study details and varied only the words introducing them. Gemini gave stable conditional responses on 8 of 150 records with neutral wording and 138 with an explicit restriction. With the restriction, the response rate was identical for conditions pharmacists judged material (15 of 16) and immaterial (60 of 64). In a follow-up, removing only the words “valid only” reduced conditional answers from 60 to 18 for immaterial conditions and from 15 to 14 for material ones. A model can therefore reproduce a qualification with high consistency while showing little discrimination about its relevance. Three executable examples illustrate how to preserve the measurement separately from an interpretation of its applicability.

## Significance Statement

A study finds that one drug leaves another drug’s concentration unchanged after a single dose. Can we apply that finding to repeated treatment? We presented the same study details to a language model, introducing them as either study details or a limit on when the finding holds. That change in wording shifted the model’s answer on most examples. With an explicit limit, the model qualified its answers just as often for conditions pharmacists judged unimportant as for those they judged important. Evaluations that reward agreement with a supplied interpretation can miss this distinction. Keeping the measurement separate lets a reader reconsider the interpretation.

## Introduction

A negative result answers the question a study asked. Its reuse often requires answering a different question. A study of how drug A affects exposure to drug B after one dose, for example, leaves open what happens after repeated dosing, whether B changes exposure to A and whether the two drugs have additive effects. Interaction resources routinely catalogue positive findings (1, 2). A missing entry can represent either a study with a negative result or a question for which no evidence was collected.

These distinctions matter when deciding which interaction alerts deserve attention. Clinicians override many alerts (3). Incorporating patient-specific circumstances can remove unnecessary alerts while retaining sensitivity (4, 5). That approach depends on knowing what was studied. Language models also answer questions about drug pairs, sometimes by extrapolating from the drug class (6).

Regulators require studies of potential interactions with likely co-medications (7). Among studies submitted for US approvals in 1992–1997, 15% led to a clinically significant labeling statement (8). In a later survey covering 1998–2022, 49.3% fell within the prespecified no-effect bounds on a composite exposure measure (9). A management recommendation addresses a different question. Shugg et al. coded the absence of management information as no dose adjustment recommended (9). Alhurayri et al. identified interaction mechanisms for 14 oral anticancer drugs without actionable recommendations in the corresponding labels (10). These findings motivate separating measured effects, regulatory judgments and prescribing advice.

Earlier work compiled exposure data for prediction (2), extracted statements and drug roles from labels (11, 12), classified evidence of non-interaction (13, 14) and represented evidence for and against proposed mechanisms (15–18).

We asked two questions. How much of a negative result survives when studies become drug-pair records? And when a model repeats a restriction, does it distinguish a detail of the study from a limit on where the finding applies? We traced directional claims to US labels, compared them with European labels and a manually curated resource, and linked the recorded pairs to US medication use. We then varied how the same study details were introduced to a model and compared its responses with pharmacist judgments.

Jang et al. reported 2,438 label-derived negatives for training an exposure model (2). In a comparison with their downloadable workbook, 560 directional statements in our reference had no mapped match. This work also builds on earlier efforts to represent drug-interaction mechanisms (19) and to assemble non-interaction evidence (20, retracted). No data from the retracted resource entered the reference. The present analysis complements a study of evidence-graded negative controls for interaction evaluation in pharmacovigilance data (21).

## Results

### A sentence-traceable reference of documented non-interactions

We searched 264,800 US labels with interaction or pharmacology text from openFDA (22). Rules proposed 115,275 records. A language model read each distinct candidate unit four times under two prompt orders. We retained consistent readings when the two extractors agreed on the finding and did not assign opposing single directions (*SI Appendix*, S2).

Among 5,250 unflagged units, 4,547 (86.6%) passed the checks. Agreement under swapped prompt order was high for acceptance, finding and direction (Cohen’s κ = 0.93, 0.90 and 0.97). Presentation order changed 2.4% of first-run decisions against a repeated-execution floor of 0.8% (23). We excluded all unstable units (*SI Appendix*, Table S2a).

The reference holds 1,032 directional statements (perpetrator → victim) and 72 undirected ones, covering 955 drug pairs and 509 ingredients normalized to RxNorm. Every statement links to its sentence, label set identifier, version and section. The extraction involved no manual curation (Fig. 1).

PK-DDI DB (2) independently encodes findings from the same type of source. Of 472 directional statements in both resources, 461 (97.7%) were negatives by its exposure criterion. The other 11 were changes the labels judged clinically insignificant. Coverage was lower. Among 971 text-coded negatives with a negation and both drug names still present together in a label, we recovered 333 in the same direction (34.3%, 95% CI 31–37%) and 376 at the pair level (38.7%). Of 638 misses, 447 never became candidates and 191 failed later checks. Six extra patterns brought 263 additional misses to the candidate stage. In a separate December screen, automated readings supported the benchmark direction for 198 of 284 evaluable misses matched only by the extra patterns (*SI Appendix*, S2). These diagnostics leave the reference unchanged.

### Most pairs in the reference have a result in one direction

The reference assigned both directions to 136 of 955 pairs (14.2%), one direction to 760 (79.6%) and neither direction to 59 (6.2%). For 76 of 1,032 directional statements, the assignment rested solely on symmetric wording such as “no clinically significant interaction between A and B.” Treating such evidence as undirected reduced the number of bidirectional pairs to 94 (9.8%) and increased the one-direction count to 768 (80.4%). Withholding the two assignments questioned during review lowered the bidirectional share to 14.0% (*SI Appendix*, Tables S3b–c). The analyses below retain the original assignments unless indicated.

In a stratified sample of 200 statements, pharmacists confirmed 181 directions, rejected two and judged 17 uncertain. The weighted confirmation rate was 88.6% (95% CI 83.5–93.7%). They confirmed only one of 13 assignments based solely on symmetric wording, compared with 180 of the other 187 (*SI Appendix*, S16).

The asymmetry recurred in two other sources. Applying the same rules to 1,162 European Medicines Agency product information documents gave 329 pairs, of which 61.4% were documented in one direction only, against 63.3% for FDA labels at the same pipeline stage (Fig. 2). Of 99 pairs whose direction both regulators resolved, 79 had identical direction sets, 16 overlapped and 4 were complementary, each regulator documenting the direction the other omitted. The same asymmetry appears in a resource built by hand: in PK-DDI DB, whose negatives were curated manually from exposure ratios (2), only 535 of 2,289 distinct-drug pairs with a negative finding (23.4%) are recorded in both directions.

We also assessed mechanistic information for all directional records. Using the FDA tables of clinical index inhibitors, inducers and substrates (24), the table-based rule returned no pathway for the opposite direction for only 129 of 1,032 statements and returned an indeterminate result for 888, because at least one drug was absent from the tables.

### Non-interaction is dimension-specific and regulatory

Of the 1,032 directional statements, 961 (93.1%) concern pharmacokinetics only, 45 both pharmacokinetics and pharmacodynamics, 14 pharmacodynamics only and 12 do not say. A statement that drug A does not change the exposure of drug B is silent on whether their effects add up, for example on sedation, bleeding or blood pressure.

The statements are clinical-relevance judgments, not equivalence claims. For 58 statements we linked a table entry by ordered ingredient pair. The aggregate grade placed 46 in the conventional 0.80–1.25 band, 10 in the weak-change group and 2 in the strong-change group. A match on ingredients and direction alone cannot establish that the sentence and table describe the same study. Both strong cases come from one label, which reports no clinically significant change in doravirine concentrations with ketoconazole and with ritonavir while its own table shows doravirine exposure ratios of 3.06 and 3.54. The clinical judgment thus allowed substantial changes in exposure. Across the separate PK-DDI DB comparison, 11 overlapping statements fell outside its 0.80–1.25 band (2).

### Non-interaction is often conditional

We classified each of 2,548 evidence sentences twice (98.6–99.3% agreement by field). A statement received a restriction flag only if all supporting sentences carried a qualifying restriction. Some conditions describe ordinary use, such as taking avanafil on demand. We used information on routes, marketed forms and dosing to distinguish such conditions from possible limits on extrapolation (*SI Appendix*, S6).

The initial classifier flagged 150 of 1,032 directional statements (14.5%). After four case decisions, the normal-use rule classified 50 as ordinary use and 68 as restricted, leaving 32 unresolved. Counting none or all of those 32 as restricted gives a range of 6.6–9.7%.

Two pharmacists rated 200 statements. One had seen the other’s worksheet before rerating a reordered blank copy. A third resolved 27 disagreements. Reviewers judged a condition material for 16 of 80 flagged statements and 5 of 120 others, a weighted 6.5% (95% CI 3.2–9.8%). Agreement before adjudication was 90.5% (κ = 0.51). Among flagged statements, the rule and final judgments agreed poorly (κ = 0.11 with unresolved cases treated as restricted). Pharmacists judged 18 of 23 sampled single-dose restrictions extendable. Yet dosing can matter. In one label, a single rifampin dose left selpercatinib exposure largely unchanged while repeated doses reduced it by 87%. Other studies also found exposure changes more frequently with multiple doses (9).

### What a search can miss about widely used pairs

We linked directional records to the US National Health and Nutrition Examination Survey (NHANES), 2017–March 2020 (25). Of 15,560 participants, 657 reported both ingredients of an eligible pair in separate products during the preceding 30 days. They represented 14.3 million residents (SE 1.1 million). Eligibility required at least one directional finding without a strong restriction under the normal-use rule. Pairs recorded in one direction accounted for 12.5 million residents (SE 0.9 million), and those recorded in both for 3.1 million (SE 0.5 million). The groups overlap (Fig. 3A). Excluding assignments based only on symmetric wording left the one-direction estimate at 12.5 million (*SI Appendix*, S7).

An entry in one direction can coexist with a measurement in the other. A model reviewing selected passages flagged 149 of 760 pairs as having a reverse clinical result, including 55 possible interactions. For 512 pairs it found no such result in the supplied context. The remaining 99 were unresolved. An expanded search recovered reverse measurements for at least four pairs in the second group. The combination label for amlodipine and atorvastatin reported both directions. Two pravastatin comparisons and one ezetimibe comparison appeared in tables. Excluding these four examples reduced the estimated number of residents covered by the negative search result from 8.52 to 4.84 million (Fig. 3B). This sensitivity to retrieval precludes estimating how many people used pairs with an unstudied direction.

An estimated 3.2 million residents (SE 0.6 million) used a pair whose documented non-interactions in the reference were all classified as restricted when unresolved cases were retained (1.0 million if every statement awaiting review were normal use). Levothyroxine with omeprazole accounted for about 2 million users. The finding covers a specific oral solution, while absorption of tablets depends on gastric acidity (27–29). Pharmacists judged this restriction material.

### What databases and language models retain about a negative finding

**An interaction database.** DDInter 2.0 (30) listed 251 of 735 covered pairs as interactions. Its downloadable records lack direction and mechanism. Only three of the 251 pairs had negative findings in both directions for both exposure and pharmacodynamic effect. In D3 (19), 56 of 96 overlapping pairs with interaction mechanisms had only pharmacodynamic mechanisms. A listing and a negative result may therefore concern different outcomes (*SI Appendix*, S10).

**Language models.** We asked four models from three developers whether the perpetrator changes the victim's exposure to a clinically significant degree, with no label text, twice per model: 1,032 documented non-interactions, 894 established interactions from the FDA index tables (strong inhibitor or inducer with a sensitive substrate) and 698 reversed versions of those interactions. We report answers that were identical in both runs (*SI Appendix*, Table S8a).

The four models recognized 88.0–99.7% of established interactions. They warned more often on negative findings recorded in only one direction than on those recorded in both (5.1–10.6% versus 1.1–1.9%, Fig. 4A). Stratifying by either drug preserved the direction of the association, with few informative warnings (*SI Appendix*, S8b). Three models gave unqualified negative answers on 73–87% of flagged statements.

In 18 of the 150 flagged cases, a separate model reading suggested that the label reported an interaction outside the restriction. The four models gave unqualified negative answers on 6 to 9 of those 18 cases. The subset was too small for model comparisons.

With three response options, Sonnet 5.5 transferred a negative finding to the reverse direction on 54.5–58.0% of items supplied with evidence. On the 150 flagged items, stable unqualified answers rose from 77.3% without evidence to 97.3% with a sentence or record. In the subset of 18 with a reported interaction outside the stated conditions, the count rose from 8 to 14 (*SI Appendix*, Table S8c).

In a separate experiment, we offered a fourth answer, “no interaction only under the stated conditions.” We compared the source sentence alone with a record that included the same sentence and stated the conditions explicitly. Among the same 150 flagged statements, stable conditional answers increased from 49 to 140 for gpt-oss-120b and from 7 to 141 for Gemini 3.8 Flash (Table 1). A stable answer required the same category in both runs. Gemini gained 134 stable conditional answers and lost none. In the full gpt-oss-120b experiment, stable answers of “insufficient evidence” rose from 707 to 724 across 760 reverse queries. Stable conditional answers fell from 43 to 2 for 882 unflagged statements.

The models also retained conditions that pharmacists judged immaterial. In the 80 flagged items reviewed by pharmacists, gpt-oss-120b and Gemini retained 13 and 15 of 16 material conditions and 61 and 60 of 64 immaterial conditions, respectively. Among the five unflagged items judged material, gpt-oss-120b gave no stable conditional answer with either presentation. This exploratory comparison measures how the models use a supplied interpretation (*SI Appendix*, Tables S8d–g and S16).

**Table 1. Stable model responses to two presentations of the same evidence**

| Model and outcome | Items | Sentence | Record | Record only | Sentence only |
|---|---|---|---|---|---|
| gpt-oss, flagged | 150 | 49 | 140 | 92 | 1 |
| Gemini, flagged | 150 | 7 | 141 | 134 | 0 |
| gpt-oss, unflagged | 882 | 43 | 2 | 1 | 42 |
| gpt-oss, reverse | 760 | 707 | 724 | 18 | 1 |

gpt-oss denotes gpt-oss-120b and Gemini denotes Gemini 3.8 Flash. The first three rows count stable conditional answers. The last counts stable answers of “insufficient evidence” in a direction missing from the reference. “Only” means the response met the criterion in just that presentation. Missing and unstable responses remained in the denominator. The full 150 flagged items were paired in both models. Other Gemini arms used smaller samples and are reported separately in *SI Appendix*, Table S8f.

### The same details elicited different answers under different headings

We kept the sentence, the drug names and every study detail fixed. We changed “Condition: valid only” to “Study details:” in one of two otherwise identical records. In a new paired run, Gemini gave stable conditional responses on 138 of 150 explicit records and 8 of 150 neutral records. All eight were conditional under both wordings. Only the explicit record elicited that response on 130 items (86.7 percentage points, descriptive 95% paired bootstrap interval 81.3–92.0). Removing all items involving any one ingredient left differences of 85.7–87.8 points.

With neutral wording, Gemini qualified 5 of 16 findings judged material and 1 of 64 judged immaterial. With explicit wording, it qualified 15 of 16 and 60 of 64, respectively (93.75% in each group, Fig. 5). In a follow-up retaining the heading “Condition:” in both arms, Gemini gave 51 stable conditional answers without the words “valid only” and 139 with them. Removing the two words reduced the count from 60 to 18 among the 64 immaterial cases and from 15 to 14 among the 16 material cases. These comparisons measure stable responses under a specified prompt. The pharmacist subsets are small, and one reviewer’s prior access to ratings limits independence (*SI Appendix*, S8 and S16).

### Estimates of predictor performance depend on the choice of negatives

Unlisted pairs are common negative controls for interaction prediction (31, 32). Drug frequency can provide a shortcut for classification (33). We trained logistic regression, gradient boosting and a DeepDDI-style network (34) using 1,590 pharmacokinetic positives and random unlisted negatives. We excluded all documented pairs from baseline training and evaluated 396 documented pairs absent from DDInter.

At nominal 90% sensitivity, the three models predicted interactions for 0.6–6.0% of random pairs, 4.2–22.1% of random pairs drawn from the same drugs and 6.3–27.3% of documented pairs. The documented group exceeded the same-drug controls by 2.1–5.2 percentage points across models, with a positive difference in all 15 model and seed combinations. This pattern persisted when we excluded the 36 pairs with undirected evidence alone. With the broader DDInter positive set, call rates on documented pairs ranged from 46.9% to 64.7% (*SI Appendix*, Tables S9a–b).

Adding documented negatives to gradient boosting changed the mean call rate from 6.31% to 4.95% under a random pair split. The rate fell in three of five seeds. When we held out at least one drug from the added examples, the rate changed from 6.22% to 7.29%. Holding out both drugs gave a change from 4.78% to 8.30%. In the broader analysis, the call rate under strict holdout changed little, with two seeds lower, two higher and one unchanged; the direction is not determined. Small strict test sets and variation across designs limit conclusions about generalization beyond the added examples (Fig. 4D and *SI Appendix*, Table S9c).

### A query can identify which study details differ

We represented three label reports as linked assertions about a study, its measured outcome and its interpretation. Two queries retrieved relevant records and flagged a difference for each of three synthetic regimens. One comparison involved sotorasib with a single rifampin dose versus 28 doses. For tiotropium, a sentence naming both drugs left the direction unresolved. The pharmacokinetic section it cited identified tiotropium as the measured drug and intravenous administration as the studied route. The example regimen used inhalation. A third identified a measurement of alectinib plus its active metabolite M4 when the question concerned the parent alone (10). Changing each differing feature in turn removed just the corresponding query result. Withholding the pharmacokinetic annotation prevented directional retrieval of the tiotropium example. These are tests of the representation on selected cases (*SI Appendix*, S15).

## Discussion

The most consequential distinction in these data is between recording a study condition and deciding whether it matters in a new setting. The first task can be checked against a sentence. The second requires a judgment about the intended use. A system can do the first well and still reproduce an overly cautious interpretation. The pharmacist comparison makes this visible even when an aggregate restriction rate looks plausible.

Agreement with an annotation can reward a model for accepting the premise of a question. A record that says “valid only” supplies an interpretation of the study. The model may reasonably treat that interpretation as authoritative. With “Condition:” alone, the model retained 14 of 16 material qualifications but qualified 18 of 64 immaterial cases. This difference merits testing on a new sample selected independently of the flagging rule. The result identifies a property of the input and the response protocol. It does not establish whether the model can independently assess a proposed regimen. A direct test would supply a new regimen and require a decision against independently rated outcomes. The original three- and four-answer experiments also changed models and instructions, so they cannot isolate the effect of adding a response option.

Retrieval creates a related problem. The same drug pair can have a negative result recorded in one direction and a reverse measurement outside the selected context. Of 55 reverse queries for which a separate automated screen suggested an interaction, gpt-oss-120b returned stable “insufficient evidence” on 50 when supplied with the structured record. An answer can faithfully reflect an incomplete record. The 12.5 million residents in the one-direction group illustrate how often the recorded pairs occurred in a survey. Medication reports cannot establish same-day use, harm or how many alerts should change.

A useful evidence record should allow a later reader to disagree with an interpretation while retaining the underlying observation. Prior work represents supporting and refuting evidence (15–18) and recommends retaining provenance (35). For a negative finding, the measured outcome, standard of relevance and regimen are also essential. A formal negation of a drug-pair relation (36) would lose these details. We instead encode a positive assertion about a study outcome and link separate interpretations to it using nanopublications (37, 38) (*SI Appendix*, S15). A reader can then retrieve the dose, route or analyte behind a discrepancy without relying on a single restriction flag. Direction-aware predictors (39) could be evaluated against the specific direction measured. For models with symmetric inputs, our results show how much the measured call rate depends on the comparison pairs.

Our primary extraction covered single-ingredient US labels and depended on an incomplete set of candidate rules. The European comparison used English documents. Symmetric language sometimes obscured direction. Only two pharmacist fields received duplicate ratings. The poor agreement on individual restrictions makes the restricted-use estimate sensitive to unresolved cases. One model family contributed to extraction and evaluation. Both four-answer models saw all flagged items, but only gpt-oss-120b saw every reverse and unflagged item. We tested wording controls in Gemini alone. Our results concern the specified prompts and versions. A conflict between sources can also survive extraction, as for quinidine and metoprolol (*SI Appendix*, S7). Neither label agreement nor the query examples establish clinical utility.

## Materials and Methods

Extraction was automated. Pharmacists evaluated a stratified sample after extraction, and four case decisions informed the subsequent normal-use analysis. The supporting information describes the protocols and the associated scripts.

**Labels.** openFDA drug label snapshot (14 files, retrieved 17 November 2026). Ingredients were normalized to RxNorm (40) (release of 2 November 2026) with DailyMed set-identifier mappings; the reference is restricted to single-ingredient labels. A separate retrieval audit used the 18 December openFDA release, including combination labels and tables. We kept both snapshots distinct (*SI Appendix*, S2 and S7).

**Extractor A (rules).** A negation lexicon, partner detection against 2,660 RxNorm ingredients, direction from the grammatical subject and object of the negated clause, and seven flags for weak evidence (*SI Appendix*, S2).

**Extractor B (language model).** claude-sonnet-5-5 through a batch interface with a strict JSON schema and default sampling settings, four runs (two presentation orders, each repeated). Acceptance required agreement of A and all four runs on the finding and a consistent direction; units on which A and B gave opposite single directions (138) or on which B's runs disagreed (59) were rejected. Where B left the direction unspecified, A's direction was used (162 units, all phrased "between A and B"; sensitivity analysis in *SI Appendix*). Execution stability was assessed with ridi-check 0.10.1 (23).

**Numeric grade.** We matched tables to statements by ordered ingredient pair. A ratio at or below 0.50 or at or above 2.00 assigned the record to strong change. Otherwise, any ratio outside 0.80–1.25 assigned weak change. The remaining point estimates were inside the band. We then aggregated records within each direction (*SI Appendix*, S4). The band describes point estimates and does not establish formal equivalence.

**Reverse direction.** We classified pathway coverage in FDA index tables (24) and searched labels for other passages naming each pair. We compared the original model classifications with an expanded search, retaining the original categories for a deletion sensitivity analysis (*SI Appendix*, S7).

**EMA replication.** Section 4.5 of 1,162 originator product information documents (English), extractor A rules (*SI Appendix*, S5).

**PK-DDI DB comparison.** The released PK-DDI DB file (4,277 directional rows) was mapped from DrugBank to RxNorm through Wikidata; a pair is negative when its fold change lies within 0.80–1.25 (2). Used for analysis only. Recall (step 30): rows coded 1.00 (no effect stated in the label text), counted when a current label of either drug still has a sentence naming both drugs with a negation cue; a row is recovered when the reference holds a statement for the pair in the same direction.

**Conditions.** We retained fields on which two claude-sonnet-5-5 readings agreed. We applied a fixed normal-use rule and four case decisions, then compared classifications with pharmacist assessments in a stratified random sample (seed 20261123). Review materials omitted the model fields. We report the conduct deviation in S16. A separate analysis compared evidence outside the restriction with a random control of 150 general statements (*SI Appendix*, S6).

**Population estimates.** We split NHANES prescription names into ingredients, matched names to the reference, and counted distinct participants across separate products (25). We applied interview weights and estimated Taylor-series standard errors by survey stratum and primary sampling unit (26). We treated unresolved restrictions as restricted, excluded undirected-only pairs from the primary union and recomputed participant unions after each exclusion.

**Interaction database and D3.** DDInter 2.0 downloadable files (30) (analysis only; not redistributed). D3 gold annotations (19) mapped from UMLS to RxNorm through Wikidata (1,064 of 1,599 concepts).

**Language models.** We presented 2,624 three-option questions twice to each of four models using Anthropic or OpenRouter. In separate tests, we varied the evidence provided to Sonnet 5.5, then used a four-option protocol with gpt-oss-120b (8,988 calls, 44 invalid) and Gemini 3.8 Flash (850 inputs, two passes). We retained missing and discordant answers in denominators. The original reverse screen supplied gpt-oss-120b with up to ten additional passages naming both drugs and selected mechanistic text. The two readings agreed on 89% of statuses (*SI Appendix*, S7–S8 and S11).

**Evidence representation.** We encoded the study, measurement and interpretation in linked named graphs. We verified source sentences against versioned product labels, checked logical consistency with HermiT and queried three synthetic regimens with SPARQL. We changed one fact at a time and withheld one direction annotation to test which results depended on them (*SI Appendix*, S15).

**Post hoc comparisons.** We matched repeated items by set and ordered drug names, linked pharmacist ratings by statement identifier and recalculated coverage after removing disputed or symmetric-only assignments. Two wording experiments used the same 150 records and independent calls for each presentation. We designed the second after seeing the first, analyzed both separately and repeated each arm twice (*SI Appendix*, S3, S8 and S16).

**Prediction models.** The main positive set combined 1,276 DDInter pairs with a metabolic or transporter pathway in FDA tables and 703 index pairs, with 382 in common. Filtering the 1,597 unique candidates for documented pairs and feature availability left 1,590. The supplementary analysis used 30,000 DDInter pairs (seed 7). We encoded drugs by structural fingerprints and ATC level-2 classes. Three symmetric pair models used random unlisted negatives and excluded every documented pair from baseline training. We fixed the order of sampled pairs before fitting (*SI Appendix*, S13). We added documented negatives to gradient boosting with sample weight 5 in five folds per seed. We split the added negatives by pair or held out at least one or both drugs of each test pair from the added set. The base model could still have seen those drugs (*SI Appendix*, S9).

**Statistics.** We report Cohen’s κ for agreement, Wilson intervals for proportions and Taylor intervals for survey totals. We assessed warning rates with Fisher’s exact test and stratified Mantel–Haenszel odds ratios. For prediction we report AUROC and interaction calls at the tenth percentile of held-out positive scores across five seeds, with drug-matched and degree-weighted controls (*SI Appendix*, S9).

**Use of AI tools.** In addition to the model experiments and automated extraction described above, the authors used Claude (Anthropic) and ChatGPT (OpenAI) for assistance with programming, execution and verification of analyses, drafting and revision. The authors are responsible for the analyses and text.

## Data, Materials, and Software Availability

The versioned reference and worked TriG examples (CC BY 4.0) and the accompanying analysis code (MIT) are deposited in Zenodo at https://doi.org/10.5281/zenodo.25629323, which resolves to the latest version. The reference links statements to evidence sentences and label versions. The deposit includes the additional fields, sensitivity analyses and aggregate review results, wording contrasts, search specifications and survey sensitivity analyses, and the input manifest and replay instructions for the reference builder. Identifiable review worksheets remain private. The ridi-check software is available at https://doi.org/10.5281/zenodo.24193754. The label, terminology and population inputs are identified in *SI Appendix*, S1 and S13. Reproducing comparisons with DDInter, D3 and PK-DDI DB requires obtaining those inputs from their providers.

## Acknowledgments

The authors received no specific funding for this work.

## References

1. S. Ayvaz et al., Toward a complete dataset of drug-drug interaction information from publicly available sources. *J. Biomed. Inform.* **55**, 206–217 (2015).
2. H. Y. Jang et al., Machine learning-based quantitative prediction of drug exposure in drug-drug interactions using drug label information. *NPJ Digit. Med.* **5**, 88 (2022).
3. H. van der Sijs, J. Aarts, A. Vulto, M. Berg, Overriding of drug safety alerts in computerized physician order entry. *J. Am. Med. Inform. Assoc.* **13**, 138–147 (2006).
4. J. Horn, S. Ueng, The effect of patient-specific drug-drug interaction alerting on the frequency of alerts: A pilot study. *Ann. Pharmacother.* **53**, 1087–1092 (2019).
5. S. N. Shah, D. L. Seger, J. M. Fiskio, J. R. Horn, D. W. Bates, Comparison of medication alerts from two commercial applications in the USA. *Drug Saf.* **44**, 661–668 (2021).
6. F. Y. Al-Ashwal, M. Zawiah, L. Gharaibeh, R. Abu-Farha, A. N. Bitar, Evaluating the sensitivity, specificity, and accuracy of ChatGPT-3.5, ChatGPT-4, Bing AI, and Bard against conventional drug-drug interactions clinical tools. *Drug Healthc. Patient Saf.* **15**, 137–147 (2023).
7. International Council for Harmonisation, "M12 Drug Interaction Studies" (ICH Harmonised Guideline, adopted 21 May 2024; issued by the US Food and Drug Administration as final guidance, August 2024).
8. P. J. Marroum et al., In vivo drug-drug interaction studies: A survey of all new molecular entities approved from 1987 to 1997. *Clin. Pharmacol. Ther.* **68**, 280–285 (2000).
9. T. Shugg et al., How drug–drug interaction studies inform drug labeling: A survey of US Food and Drug Administration-approved new molecular entities from 1998 to 2022. *Clin. Pharmacol. Ther.* **120**, 399–411 (2026). https://doi.org/10.1002/cpt.70264.
10. F. Alhurayri et al., Pharmacokinetic drug–drug interaction potential of oral anticancer drugs. *Clin. Pharmacol. Ther.* **119**, 1614–1627 (2026). https://doi.org/10.1002/cpt.70253.
11. R. Boyce, G. Gardner, H. Harkema, "Using natural language processing to extract drug-drug interaction information from package inserts" in *Proceedings of the 2012 Workshop on Biomedical Natural Language Processing (BioNLP 2012)* (Association for Computational Linguistics, 2012), pp. 206–213.
12. J. Zirkle et al., Deep learning-enabled natural language processing to identify directional pharmacokinetic drug–drug interactions. *BMC Bioinformatics* **24**, 413 (2023).
13. P. D. Hansten, J. R. Horn, T. K. Hazlet, ORCA: OpeRational ClassificAtion of drug interactions. *J. Am. Pharm. Assoc.* **41**, 161–165 (2001).
14. A. Dmitriev et al., Prediction of severity of drug-drug interactions caused by enzyme inhibition and activation. *Molecules* **24**, 3955 (2019).
15. R. D. Boyce, C. Collins, J. Horn, I. Kalet, Computing with evidence. Part I: A drug-mechanism evidence taxonomy oriented toward confidence assignment. *J. Biomed. Inform.* **42**, 979–989 (2009).
16. R. D. Boyce, C. Collins, J. Horn, I. Kalet, Computing with evidence. Part II: An evidential approach to predicting metabolic drug-drug interactions. *J. Biomed. Inform.* **42**, 990–1003 (2009).
17. J. Schneider et al., "Formalizing knowledge and evidence about potential drug-drug interactions" in *Proceedings of the International Workshop on Biomedical Data Mining, Modeling, and Semantic Integration (BDM2I 2015)*, D. Song, A. Fermier, C. Tao, F. Schilder, Eds. (CEUR Workshop Proceedings, vol. 1428, 2015), paper 10.
18. J. Utecht, M. Brochhausen, J. Judkins, J. Schneider, R. D. Boyce, Formalizing evidence type definitions for drug-drug interaction studies to improve evidence base curation. *Stud. Health Technol. Inform.* **245**, 960–964 (2017).
19. A. Noor, A. Assiri, S. Ayvaz, C. Clark, M. Dumontier, Drug-drug interaction discovery and demystification using Semantic Web technologies. *J. Am. Med. Inform. Assoc.* **24**, 556–564 (2017).
20. A. Assiri, A. Noor, Anti-DDI resource: A dataset for potential negative reported interaction combinations to improve medical research and decision-making. *J. Healthc. Eng.* **2022**, 8904342 (2022). Retracted in: *J. Healthc. Eng.* **2023**, 9892301 (2023).
21. A. Noor, Evidence-graded negative controls for drug-drug interaction evaluation. Unpublished manuscript.
22. T. A. Kass-Hout et al., OpenFDA: An innovative platform providing access to a wealth of FDA's publicly available data. *J. Am. Med. Inform. Assoc.* **23**, 596–600 (2016).
23. A. Noor, ridi-check (software). Zenodo. https://doi.org/10.5281/zenodo.24193754. Deposited 2026.
24. US Food and Drug Administration, Drug development and drug interactions: Table of substrates, inhibitors and inducers. https://www.fda.gov/drugs/drug-interactions-labeling/drug-development-and-drug-interactions-table-substrates-inhibitors-and-inducers. Accessed 18 November 2026.
25. B. Stierman et al., National Health and Nutrition Examination Survey 2017–March 2020 prepandemic data files: Development of files and prevalence estimates for selected health outcomes. *Natl. Health Stat. Rep.* **158** (2021).
26. J. D. Parker et al., National Center for Health Statistics data presentation standards for proportions. *Vital Health Stat. 2* **175**, 1–22 (2017).
27. M. Centanni et al., Thyroxine in goiter, *Helicobacter pylori* infection, and chronic gastritis. *N. Engl. J. Med.* **354**, 1787–1795 (2006).
28. I. Sachmechi et al., Effect of proton pump inhibitors on serum thyroid-stimulating hormone level in euthyroid patients treated with levothyroxine for hypothyroidism. *Endocr. Pract.* **13**, 345–349 (2007).
29. C. Seng Yue, S. Benvenga, C. Scarsi, L. Loprete, M. P. Ducharme, When bioequivalence in healthy volunteers may not translate to bioequivalence in patients: Differential effects of increased gastric pH on the pharmacokinetics of levothyroxine capsules and tablets. *J. Pharm. Pharm. Sci.* **18**, 844–855 (2015).
30. Y. Tian et al., DDInter 2.0: An enhanced drug interaction resource with expanded data coverage, new interaction types, and improved user interface. *Nucleic Acids Res.* **53**, D1356–D1362 (2025).
31. Y. Zheng et al., DDI-PULearn: A positive-unlabeled learning method for large-scale prediction of drug-drug interactions. *BMC Bioinformatics* **20**, 661 (2019).
32. X. Lin et al., Comprehensive evaluation of deep and graph learning on drug–drug interactions prediction. *Brief. Bioinform.* **24**, bbad235 (2023).
33. A. Chatterjee et al., Improving the generalizability of protein-ligand binding predictions with AI-Bind. *Nat. Commun.* **14**, 1989 (2023).
34. J. Y. Ryu, H. U. Kim, S. Y. Lee, Deep learning improves prediction of drug-drug and drug-food interactions. *Proc. Natl. Acad. Sci. U.S.A.* **115**, E4304–E4311 (2018).
35. R. T. Scheife et al., Consensus recommendations for systematic evaluation of drug–drug interaction evidence for clinical decision support. *Drug Saf.* **38**, 197–206 (2015).
36. H. Arnaout, S. Razniewski, G. Weikum, J. Z. Pan, Negative statements considered useful. *J. Web Semant.* **71**, 100661 (2021).
37. M. D. Wilkinson et al., The FAIR Guiding Principles for scientific data management and stewardship. *Sci. Data* **3**, 160018 (2016).
38. J. M. Banda, T. Kuhn, N. H. Shah, M. Dumontier, "Provenance-centered dataset of drug-drug interactions" in *The Semantic Web – ISWC 2015*, Lecture Notes in Computer Science (Springer, 2015), pp. 293–300.
39. Y.-Y. Feng, H. Yu, Y.-H. Feng, J.-Y. Shi, Directed graph attention networks for predicting asymmetric drug–drug interactions. *Brief. Bioinform.* **23**, bbac151 (2022).
40. S. J. Nelson, K. Zeng, J. Kilbourne, T. Powell, R. Moore, Normalized names for clinical drugs: RxNorm at 6 years. *J. Am. Med. Inform. Assoc.* **18**, 441–448 (2011).

## Figure legends

**Fig. 1. From labels to a structured reference.** (*A*) Pipeline without human curation: 264,800 US labels (openFDA) → 115,275 candidate records from the rule-based extractor A → four readings by a language model (extractor B) → 4,547 candidate units accepted under the compatibility rules in S2 → 1,032 directional and 72 undirected statements covering 955 pairs and 509 ingredients, each traceable to its sentence. (*B*) The four properties of one record, illustrated with rifampin → selpercatinib: direction (the reverse is absent from this record), dimension (pharmacokinetics, not effect), standard (clinical relevance, not equivalence) and condition (a single dose of rifampin; the same label reports an 87% fall in selpercatinib AUC with repeated doses).

**Fig. 2. Most documented non-interactions cover one direction only.** Share of documented non-interacting pairs covered in both directions (dark grey), in one direction only (blue) or only by undirected statements (light grey), in four sources: the final reference (955 pairs), FDA labels after the rules only (1,160 pairs), EMA product information after the same rules (329 pairs) and PK-DDI DB, an independent manually curated resource (2) (2,289 distinct-drug pairs with a negative finding).

**Fig. 3. Recorded directions and sensitivity to retrieval.** Points show estimated numbers of US residents and bars show 95% intervals (estimate ± 1.96 Taylor SE) for reported use of separate products in the past 30 days. (*A*) Groups overlap. The union excludes pairs with undirected findings only. (*B*) The original text screen returned no reverse result for 54 eligible pairs in use. We removed amlodipine with atorvastatin, then also removed pravastatin with warfarin or digoxin and fenofibrate with ezetimibe. Each row counts people once. Survey intervals omit uncertainty in retrieval and classification. NHANES 2017–March 2020.

**Fig. 4. Language models and prediction models.** (*A*) Share of documented non-interactions on which four language models warned (answers identical in two runs, no label text), for pairs documented in both directions (grey) and in one direction only (blue). (*B*) The 150 classifier-flagged statements answered with no evidence, the label sentence, or a structured record stating direction, dimension and restriction: share answered "no clinically significant interaction" by Sonnet 5.5 with three answers (grey) and by gpt-oss-120b with four answers (blue, dashed), and share answered "no interaction only under the stated conditions" by gpt-oss-120b (blue, solid); answers identical in two runs. The models and instructions differ between formats. Table 1 reports the separate Gemini four-answer comparison. (*C*) Pairs called interactions at 90% sensitivity by three prediction models trained with pharmacokinetic interactions and randomly drawn negatives (mean of five seeds): random pairs (grey), random pairs of the same drugs as the documented pairs (open circles) and documented non-interactions (blue). (*D*) Relative change in call rates on unseen documented pairs when documented negatives are added to training (gradient boosting), with documented pairs split by pair, with at least one drug held out (drug-disjoint) or with both held out (strict) from the added documented examples; blue, pharmacokinetic positives; grey, broader DDInter positives.

**Fig. 5. Changing the wording while keeping the study details fixed.** Each line connects the percentage of items that elicited the conditional answer in both runs under each wording. The two experiments used fresh explicit controls. The 16 material and 64 immaterial cases were rated previously. The other 70 items contribute only to the full set. These are response rates, not proportions of correct clinical decisions.

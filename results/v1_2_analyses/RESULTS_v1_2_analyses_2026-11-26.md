# v1.2 analyses of 26 Nov 2026 (issues #4, #9, #10, #11)

Scripts run from `code/pipeline/` of adeebnoor/NullDDI (they import steps 05 and 17 from there). All four read the frozen release `data/NullDDI_v1.0` (pairs SHA-256 `6167fbaad0e4…`) and, for #4 and #10, the openFDA bulk labels of 17 Nov 2026. None changes the release. Scripts are in `code/`; outputs in this folder. All labels below are rule-based and unvalidated; they are scored against the pharmacist review (#2) under the rules pre-specified there.

## #11 DDInter listing: flattening, not error (`06c_ddinter_flattening_v1_2.py`)
DDInter lists 251 of the 735 documented pairs whose two drugs it covers (34.2%, the v1.1 figure). Its download has no direction or mechanism, so a listing conflicts with the labels only where the documented negatives cover both directions and both PK and PD.

| What the labels document | Pairs covered by DDInter | Listed | Share |
|---|---|---|---|
| Both directions, PK and PD | 6 | 3 | 50% |
| Both directions, PK only | 110 | 33 | 30% |
| One direction; FDA tables: no PK path for the other | 81 | 33 | 41% |
| One direction; other direction undetermined | 480 | 162 | 34% |
| One direction; FDA tables: PK path expected for the other | 9 | 5 | 56% |
| One direction; FDA tables: PK path possible | 2 | 1 | 50% |
| Undirected statements only | 47 | 14 | 30% |

3 listings can be read as conflicting with the labels; the other 248 are flattening (an undirected listing over a negative that is directional or PK-only). DDInter is used for aggregate analysis only; no row is exported.

## #9 Measured analyte, evidence type, food state (`24_schema_fields_v1_2.py`)
Of 1032 directional statements: study design named in the evidence sentence as a clinical study for 771; not named for 261 (a result is reported without the design, e.g. "X had no effect on the pharmacokinetics of Y"); no statement rests on in vitro, PBPK or population-PK sentences alone. Analyte: drug only 913, a metabolite named 78, another endpoint (INR, QTc, ...) 38, one combined parent+metabolite measure 3: NDDI-00490 posaconazole -> alectinib, NDDI-00495 esomeprazole -> alectinib, NDDI-01016 rifampin -> alectinib (alectinib plus M4; these three need the analyte field to be read correctly). Food state is stated for 3 statements only.

## #4 'Normal use' rule and the share of restricted statements (`25a_label_facts_v1_2.py`, `25b_normal_use_rule_v1_2.py`, `25c_apply_normal_use_v1_2.py`)
The rule and its thresholds are in the docstring of 25b; facts per drug come from all its openFDA labels (routes, brands, Dosage Forms and Strengths, Dosage and Administration). Of the 150 statements flagged as strongly restricted in v1.1 (14.5%, "one in seven"):
- normal use, not a restriction: 48 (e.g. single on-demand dose of avanafil; delayed-release duloxetine, the only form; VIMPAT and KEPPRA by brand; hydrochlorothiazide/triamterene)
- restriction holds: 68 (mostly single doses of drugs taken chronically, staggered dosing, non-usual routes)
- needs review: 34 (other formulations or routes such as XENLETA injection, TIROSINT-SOL, EMSAM transdermal, Noxafil suspension, extended-release products; combination products)

Restricted share after the rule: 6.6% if all review cases are normal use, 9.9% if all are restrictions, about one in ten to one in fifteen instead of one in seven. Per-statement decisions with reasons: `normal_use_decisions_v1_2.csv`. Not covered: dose levels (not a strong type in v1.1) and brands absent from current labels written in lower case (e.g. Zmax).

NHANES rerun (`nhanes/nhanes_variants_v1_2.json`): residents using a pair whose only statements are restricted: 3.6 million (SE 0.7) in v1.1; 3.2 million (SE 0.6) with review cases kept as restrictions; 1.0 million (SE 0.3) if they are all normal use. The difference is mostly levothyroxine with omeprazole, whose statement covers TIROSINT-SOL (an oral solution named in 2 of 291 levothyroxine labels); it stays a restriction under any reading, so the upper figure is the defensible one.

## #10 The undocumented direction (`26_reverse_direction_screen_v1_2.py`; `27a`/`27b` prepared)
For the 760 pairs documented in one direction, both drugs' labels (Drug Interactions, Clinical Pharmacology, Pharmacokinetics; all versions) were searched for any other sentence naming both drugs. (An earlier version of this screen split sentences after lower-casing and missed most sentences; corrected here.)

| FDA-table class of the other direction | No other mention | Other sentence found | A change in the undocumented direction stated (candidate) |
|---|---|---|---|
| No PK path | 49 | 39 | 14 |
| PK path expected | 3 | 5 | 3 |
| PK path possible | 0 | 1 | 2 |
| Undetermined | 352 | 248 | 44 |

Only 404 pairs (53%) have no other sentence about the pair in either label. 63 have a sentence that states an exposure change involving the documented perpetrator, among them bexarotene halving atorvastatin AUC against the documented null for atorvastatin on bexarotene (Michel's example). In a sample of 15 of these, 6 described a change in the undocumented direction, 2 described a change in the documented direction reported by the other drug's label (a conflict between labels, e.g. quinidine with propafenone), and 7 were not reverse-direction interactions. The "undetermined" class of v1.1 therefore mixes pairs whose other direction is documented in the labels with pairs where it is not.

Consequence for the NHANES statement (`nhanes/nhanes_variants_v1_2.json`): residents using a one-direction pair with the other direction undetermined: 11.1 million (SE 0.9) with the normal-use rule; 10.2 million (SE 0.9) after moving the 63 candidate pairs out; 2.2 million (SE 0.5) if every pair with any other sentence were resolved. The "about 11 million" sentence cannot stand until those sentences are classified.

Classification step prepared, not run: `27a_reverse_context_v1_2.py` collects, for each of 743 pairs, the sentences naming both drugs, the other drug's inhibitor/inducer sentences and the documented perpetrator's elimination sentences; `27b_reverse_direction_llm.py` asks the extractor-B model, in two runs with agreement required, whether the text documents an interaction, documents no interaction, makes one mechanistically possible or unlikely, or does not address it, and flags conflicts in the documented direction. About 1,490 requests; run from the NullDDI folder with `RUN_REVERSE_DIRECTION_SUBMIT_CLIPBOARD.bat`, then `..._COLLECT_...`.

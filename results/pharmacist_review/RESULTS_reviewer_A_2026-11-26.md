# Pharmacist review, reviewer A (received 26 Nov 2026) — first reading

Sheet not committed (private until consent; protocol section 2). 200 statements, stratified sample (80 strong restriction, 120 other). Compared with the frozen release `NullDDI_v1.0` after receipt. Reviewer B not yet returned; nothing below is final.

| Field | Result | 95% CI (Wilson) |
|---|---|---|
| Null finding supported by the label text | 197/200 yes, 3 uncertain | 98.5% (95.7–99.5) |
| Null finding rather than a dosing recommendation | 196/200 (4 "no dose adjustment" recommendations: risperidone long-acting products, fulvestrant) | 98.0% (95.0–99.2) |
| Direction correct, all | 180 yes, 19 uncertain, 1 no | 90.0% (85.1–93.4) |
| Direction correct, statements not resting on symmetric phrasing (187) | 179 yes, 8 uncertain, 0 no | 95.7% (91.8–97.8) |
| Direction, symmetric-phrasing-only statements (13) | 1 yes, 11 uncertain, 1 no | — |
| Dimension equal to the release | 190/200 | 95.0% (91.0–97.3) |

Points to act on
1. Symmetric phrasing ("no interaction between A and B"): the reviewer reads these as pair-level nulls with no assigned direction. NDDI-00841 (tiotropium -> cimetidine) is a direction error: the full label measures only cimetidine -> tiotropium. NDDI-00214 (rivastigmine -> fluoxetine): the label studied fluoxetine -> rivastigmine. The release already flags these (`symmetric_phrasing_only`); the direction analyses need a sensitivity run that excludes them.
2. Multi-drug regimens: NDDI-00472 (itraconazole with rifampin), NDDI-00388 (docetaxel, cisplatin, fluorouracil), NDDI-00187 (naproxen plus lansoprazole), NDDI-00628, NDDI-00696: the partner's effect is not isolated. New record flag needed.
3. Material condition: 167/200 "yes", including 93/120 statements in the unrestricted stratum; the rationale lists study descriptors (dose specified, route specified, healthy volunteers) as conditions. The protocol defines these as ordinary descriptors, not material conditions. The field cannot be compared with the model until the rubric is applied; Michel's cases NDDI-00843 (single-dose metoclopramide), NDDI-00091, NDDI-00259 and NDDI-00304 were marked "yes" without a judgment on normal use.
4. Independence: 174 of 200 rationales follow one sentence template; the supplementary sheets say "supplied in chat" and "user-supplied excerpt". Ask the reviewer how the sheet was produced (any AI assistance must be disclosed; an assisted review is not an independent pharmacist audit).
5. The "Supplemental Excerpts" sheet quotes a commercial interaction monograph (risk ratings, reliability). Not for the repository or the SI.

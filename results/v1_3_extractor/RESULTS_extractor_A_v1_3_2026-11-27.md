# v1.3 extractor A: wider negation patterns (recall, issue #3), first step only

27 Nov 2026. `code/02_extract_null_statements_v1_3.py` keeps P1–P5 unchanged and adds six patterns (P6–P11) for wordings found among label-stated nulls that v1.2 missed (step 30): passive "is/are/was not altered/affected", "did not affect the steady-state pharmacokinetics / pharmacokinetic parameters", "had/revealed no effect (of X) on Y pharmacokinetics/bioavailability", "no (significant) change/alteration in ... pharmacokinetics", "no interaction was seen/observed/reported", "were unaffected/unchanged". All other rules and flags unchanged; same 264,800 labels.

| | v1.2 | v1.3 |
|---|---|---|
| Candidate records (label × sentence × partner) | 115,275 | 234,292 |
| Unique sentence–partner units (what extractor B reads) | 7,679 | 14,883 (7,204 new) |
| Unique sentences | 3,247 | 6,483 (3,236 new) |
| Drug pairs with any candidate | 2,263 | 3,717 |
| PK-DDI text nulls in scope that v1.2 missed (638): now a candidate | 191 | 454 (71%) |

Candidate coverage of the 971 in-scope PK-DDI text nulls rises from 54% to 81%. If extractor B and the checks accept the new candidates at the v1.2 rate (64% of covered rows), directional recall would rise from 34% to about 52%. Not yet run: extractor B and the downstream steps on the 7,204 new units, and a pharmacist sample of the new statements. Nothing in the v1.2 draft uses these candidates.

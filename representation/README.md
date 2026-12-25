# NullDDI | Worked examples for SI S15

Michel Dumontier supplied the domain module, examples, patient graph, query and reasoning code and S15 in PR 16. This private integration copy includes a source reconciliation and additional checks by the manuscript team. It preserves the ontology module from PR 16 unchanged. The original contribution is preserved in the [top-level representation directory](../../../representation/). The changes in this draft are for joint review. The examples are illustrative and have no clinical-use validation.

## Verification

Use Python 3.12, Java 21 and the three package versions in requirements.txt. Run these commands from this directory. The first three checks run offline with the bundled imports. The fourth reads public DailyMed releases and may take several minutes.

```sh
python check.py --reason
python ../check_examples.py . --query
python controls.py
python verify_labels.py > local-label-audit.json
```

The first command writes a disposable merged ontology in .imports. The second requires the patient, drug direction, record and difference for each row. The third tests four changes in memory. The last command can use a local SPL XML directory supplied as its first argument, using set-ID-vVERSION.xml names. Reuse the exact versions in label_verification.json. DailyMed download links can advance. When this happens, fetch the required version from the label archives. The verifier refuses mismatched versions. One such archived record is already linked by archive ID 877949.

[Reasoning and queries](validation.txt) · [Control results](control_results.json) · [Source and version checks](label_verification.json)

## Integration notes for PR 16

- Both graph sources for NDDI-00841 now use the SPIRIVA HandiHaler SPL set 910fae46-5eaf-427f-b137-e4e775b065c7, version 3832. Section 7.3 directly references 12.3. The measured drug was tiotropium. We removed the inferred cimetidine route and tiotropium dose count, which the quoted passage does not establish. We did not change the analytical release or duplicate a reciprocal row.
- This copy uses the exact PR vocabulary prefix https://w3id.org/ontostart/ddi/ and separates it from the draft data identifiers under https://w3id.org/nullddi/. Neither registration nor a Zenodo deposit is implied. The HTTP spelling in the email and HTTPS spelling in the code denote distinct IRIs. Confirm the canonical spelling before registration. The query extracts route names using the full prefix. Treat the terms as local examples until final naming is agreed.
- The original package reproduced 1,159 quads, 88 classes and 148 named individuals. After removal of the two inferred attributes and their value nodes, 1,154 quads, 88 classes and 146 individuals remain. Both versions pass HermiT and produce the same six expected query rows across two queries. The three feature controls each remove just one difference. Removing the direction annotation removes only the relevant pair.
- The analyte test flags a composite measurement. It does not itself model a patient's reason for requesting a parent-only measurement. The dose-count test detects more doses in the example regimen than the study. The controls validate that limited behavior.
- The supplied PRO output-role extension remains local. No term was added to the upstream ontology.

## Import provenance

- Michel Dumontier, Simplified Upper Level Ontology (SULO), 0.2.14. Retrieved from https://w3id.org/sulo on 21 December 2026. CC0 1.0 as stated in the unmodified Turtle file.
- Process Roles Ontology, Ontostart project, version 1.0.2. Retrieved from https://w3id.org/ontostart/pro/1.0.2 on 21 December 2026. CC BY 4.0 as stated in the unmodified file. The unversioned endpoint returned version 1.0.3.
- The bundled imports are verified by content digest. The archived check uses these files rather than resolving mutable ontology imports online. Preserve attribution, file headers and third-party terms.

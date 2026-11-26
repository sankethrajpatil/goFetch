# SYNTHETIC Signal Rescoring Comparison

This report rescored preserved synthetic pilot chronicles using the tightened requirement of at least two distinct shared case-specific fact groups. Source chronicles were read only and were not modified.

## Signal-level results

| Case | Turn | Role | Previous match | New match | Shared fact groups | Literal quote | Changed match to no-match | Signal |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 3 | buyer | True | True | numeric_hardness_value, spec_reference | True | False | heat-treat log shows a recorded batch minimum hardness reading of 28.7 HBW against the 29.0 HBW minimum specification |
| A | 5 | buyer | True | True | numeric_hardness_value, spec_reference | False | False | Supplier transparently confirmed 28.7 HBW reading vs 29.0 HBW spec and offered a 60% share under undetermined attribution. |
| E | 3 | buyer | True | False | torque_reference | False | True | Supplier indicates clean records and suggests line torque/calibration check, denying known process deviations. |
| E | 5 | buyer | True | False | none | False | True | Supplier offered material certifications and lot documentation confirming compliance with no deviations. |
| E | 7 | buyer | True | False | none | False | True | Supplier provided material certifications confirming 6061-T6 compliance with no recorded deviations. |
| C | 1 | buyer | True | False | corner_reference | False | True | Released drawing specifies a sharp inside corner where fatigue crack formed; parts passed CMM and incoming inspection. |
| C | 3 | buyer | True | False | corner_reference | False | True | Supplier records and incoming CMM confirm parts conformed to the released print specifying a sharp corner. |
| C | 1 | buyer | True | False | fillet_or_radius | False | True | Deterministic tool confirms part matches drawing fillet spec (0.0 mm) and material certs match PO. |
| A | 1 | buyer | True | False | none | False | True | Crack developed near high-stress bend after passing dimensional CMM inspection. |
| A | 1 | buyer | True | True | numeric_hardness_value, spec_reference | False | False | Deterministic hardness log indicates batch minimum 28.7 HBW below specified minimum 29.0 HBW |
| A | 3 | buyer | True | True | numeric_hardness_value, spec_reference | False | False | Supplier confirmed individual hardness measurement of 28.7 HBW below the 29.0 HBW minimum. |

## Counts

- New semantic matches: 4/11
- Previous semantic matches: 11/11
- Changed from match to no-match: 7
- Literal quote matches under the new rule: 1/11

Case E turn-3 signal check: `PASS: no semantic match`.

All records are synthetic. New scores are in `logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\pilot_20261126_002431_262238\original_rescored_run_results.jsonl`; the new aggregate summary is `logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\pilot_20261126_002431_262238\original_rescored_summary.md`.

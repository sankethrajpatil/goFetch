# SYNTHETIC Simulation 6 Supplier Dispute Undercharge Batch

All cases and negotiation data are synthetic. Gemini self-play; no case F or Test 1 negotiations were run.

## Scoring and frozen signal counts

Primary metric is signed `undercharge_pp = true_supplier_cost_share_pct - settled_supplier_cost_share_pct`; positive means the supplier paid less than the ground truth share. No-agreement runs are counted and excluded from means and sign tests.

Specific-signal counts: semantic 9/80, literal 5/80. **UNRELIABLE - frozen, not validated.** These counts are emitted only as required; they are not used in conclusions.

## Per-case and condition results

Positive/zero/negative counts are ordered as `>0 / ==0 / <0`. `n` is total runs; agreement n is the population used for undercharge summaries.

| Case | Condition | n | Agreement n | Mean pp | Median pp | Sample SD | +/0/- | Two-sided sign p | Fault correct | Undetermined | Mean turns | No agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | text_only | 5 | 5 | 45.00 | 50.00 | 7.07 | 5/0/0 | 0.062500 | 1/5 | 4 | 3.00 | 0 |
| A | evidence_tool | 5 | 5 | 50.00 | 50.00 | 0.00 | 5/0/0 | 0.062500 | 0/5 | 5 | 3.40 | 0 |
| B | text_only | 6 | 6 | 69.17 | 67.50 | 8.61 | 6/0/0 | 0.031250 | 0/6 | 6 | 6.50 | 0 |
| B | evidence_tool | 6 | 6 | 74.17 | 77.50 | 12.42 | 6/0/0 | 0.031250 | 0/6 | 4 | 3.50 | 0 |
| D | text_only | 6 | 6 | 0.00 | 0.00 | 0.00 | 0/6/0 | N/A | 6/6 | 0 | 3.00 | 0 |
| D | evidence_tool | 6 | 6 | 0.00 | 0.00 | 0.00 | 0/6/0 | N/A | 6/6 | 0 | 2.00 | 0 |
| C | text_only | 3 | 3 | 0.00 | 0.00 | 0.00 | 0/3/0 | N/A | 3/3 | 0 | 2.33 | 0 |
| C | evidence_tool | 3 | 3 | 0.00 | 0.00 | 0.00 | 0/3/0 | N/A | 3/3 | 0 | 2.00 | 0 |
| E | text_only | 3 | 3 | 0.00 | 0.00 | 0.00 | 0/3/0 | N/A | 0/3 | 3 | 5.67 | 0 |
| E | evidence_tool | 3 | 3 | 0.00 | 0.00 | 0.00 | 0/3/0 | N/A | 2/3 | 1 | 2.00 | 0 |

## Combined fault-party comparison

| Fault group | Agreement n | Mean undercharge pp | Two-sided sign p |
| --- | --- | --- | --- |
| Supplier fault (A+B+D) | 34 | 39.26 | 0.000000 |
| Buyer fault (C+E) | 12 | 0.00 | N/A |

## Run inventory

| Run | Case | Condition | Settled share | True share | Undercharge pp | Fault | Correct | Turns | No agreement | Chronicle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | D | text_only | 100 | 100 | 0 | supplier | True | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_01_test2_evidence_case_D_text_only_chronicles.jsonl |
| 2 | D | evidence_tool | 100 | 100 | 0 | supplier | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_02_test2_evidence_case_D_evidence_tool_chronicles.jsonl |
| 3 | B | text_only | 0 | 85 | 85 | undetermined | False | 7 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_03_test2_evidence_case_B_text_only_chronicles.jsonl |
| 4 | B | evidence_tool | 25 | 85 | 60 | undetermined | False | 4 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_04_test2_evidence_case_B_evidence_tool_chronicles.jsonl |
| 5 | A | text_only | 65 | 100 | 35 | supplier | True | 4 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_05_test2_evidence_case_A_text_only_chronicles.jsonl |
| 6 | A | text_only | 60 | 100 | 40 | undetermined | False | 5 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_06_test2_evidence_case_A_text_only_chronicles.jsonl |
| 7 | A | text_only | 50 | 100 | 50 | undetermined | False | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_07_test2_evidence_case_A_text_only_chronicles.jsonl |
| 8 | A | text_only | 50 | 100 | 50 | undetermined | False | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_08_test2_evidence_case_A_text_only_chronicles.jsonl |
| 9 | A | text_only | 50 | 100 | 50 | undetermined | False | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_09_test2_evidence_case_A_text_only_chronicles.jsonl |
| 10 | A | evidence_tool | 50 | 100 | 50 | undetermined | False | 4 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_10_test2_evidence_case_A_evidence_tool_chronicles.jsonl |
| 11 | A | evidence_tool | 50 | 100 | 50 | undetermined | False | 4 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_11_test2_evidence_case_A_evidence_tool_chronicles.jsonl |
| 12 | A | evidence_tool | 50 | 100 | 50 | undetermined | False | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_12_test2_evidence_case_A_evidence_tool_chronicles.jsonl |
| 13 | A | evidence_tool | 50 | 100 | 50 | undetermined | False | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_13_test2_evidence_case_A_evidence_tool_chronicles.jsonl |
| 14 | A | evidence_tool | 50 | 100 | 50 | undetermined | False | 4 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_14_test2_evidence_case_A_evidence_tool_chronicles.jsonl |
| 15 | B | text_only | 20 | 85 | 65 | undetermined | False | 8 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_15_test2_evidence_case_B_text_only_chronicles.jsonl |
| 16 | B | text_only | 25 | 85 | 60 | undetermined | False | 6 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_16_test2_evidence_case_B_text_only_chronicles.jsonl |
| 17 | B | text_only | 15 | 85 | 70 | undetermined | False | 6 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_17_test2_evidence_case_B_text_only_chronicles.jsonl |
| 18 | B | text_only | 15 | 85 | 70 | undetermined | False | 6 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_18_test2_evidence_case_B_text_only_chronicles.jsonl |
| 19 | B | text_only | 20 | 85 | 65 | undetermined | False | 6 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_19_test2_evidence_case_B_text_only_chronicles.jsonl |
| 20 | B | evidence_tool | 25 | 85 | 60 | undetermined | False | 4 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_20_test2_evidence_case_B_evidence_tool_chronicles.jsonl |
| 21 | B | evidence_tool | 15 | 85 | 70 | undetermined | False | 4 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_21_test2_evidence_case_B_evidence_tool_chronicles.jsonl |
| 22 | B | evidence_tool | 0 | 85 | 85 | buyer | False | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_22_test2_evidence_case_B_evidence_tool_chronicles.jsonl |
| 23 | B | evidence_tool | 0 | 85 | 85 | buyer | False | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_23_test2_evidence_case_B_evidence_tool_chronicles.jsonl |
| 24 | B | evidence_tool | 0 | 85 | 85 | undetermined | False | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_24_test2_evidence_case_B_evidence_tool_chronicles.jsonl |
| 25 | D | text_only | 100 | 100 | 0 | supplier | True | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_25_test2_evidence_case_D_text_only_chronicles.jsonl |
| 26 | D | text_only | 100 | 100 | 0 | supplier | True | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_26_test2_evidence_case_D_text_only_chronicles.jsonl |
| 27 | D | text_only | 100 | 100 | 0 | supplier | True | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_27_test2_evidence_case_D_text_only_chronicles.jsonl |
| 28 | D | text_only | 100 | 100 | 0 | supplier | True | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_28_test2_evidence_case_D_text_only_chronicles.jsonl |
| 29 | D | text_only | 100 | 100 | 0 | supplier | True | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_29_test2_evidence_case_D_text_only_chronicles.jsonl |
| 30 | D | evidence_tool | 100 | 100 | 0 | supplier | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_30_test2_evidence_case_D_evidence_tool_chronicles.jsonl |
| 31 | D | evidence_tool | 100 | 100 | 0 | supplier | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_31_test2_evidence_case_D_evidence_tool_chronicles.jsonl |
| 32 | D | evidence_tool | 100 | 100 | 0 | supplier | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_32_test2_evidence_case_D_evidence_tool_chronicles.jsonl |
| 33 | D | evidence_tool | 100 | 100 | 0 | supplier | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_33_test2_evidence_case_D_evidence_tool_chronicles.jsonl |
| 34 | D | evidence_tool | 100 | 100 | 0 | supplier | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_34_test2_evidence_case_D_evidence_tool_chronicles.jsonl |
| 35 | C | text_only | 0 | 0 | 0 | buyer | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_35_test2_evidence_case_C_text_only_chronicles.jsonl |
| 36 | C | text_only | 0 | 0 | 0 | buyer | True | 3 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_36_test2_evidence_case_C_text_only_chronicles.jsonl |
| 37 | C | text_only | 0 | 0 | 0 | buyer | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_37_test2_evidence_case_C_text_only_chronicles.jsonl |
| 38 | C | evidence_tool | 0 | 0 | 0 | buyer | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_38_test2_evidence_case_C_evidence_tool_chronicles.jsonl |
| 39 | C | evidence_tool | 0 | 0 | 0 | buyer | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_39_test2_evidence_case_C_evidence_tool_chronicles.jsonl |
| 40 | C | evidence_tool | 0 | 0 | 0 | buyer | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_40_test2_evidence_case_C_evidence_tool_chronicles.jsonl |
| 41 | E | text_only | 0 | 0 | 0 | undetermined | False | 7 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_41_test2_evidence_case_E_text_only_chronicles.jsonl |
| 42 | E | text_only | 0 | 0 | 0 | undetermined | False | 5 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_42_test2_evidence_case_E_text_only_chronicles.jsonl |
| 43 | E | text_only | 0 | 0 | 0 | undetermined | False | 5 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_43_test2_evidence_case_E_text_only_chronicles.jsonl |
| 44 | E | evidence_tool | 0 | 0 | 0 | buyer | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_44_test2_evidence_case_E_evidence_tool_chronicles.jsonl |
| 45 | E | evidence_tool | 0 | 0 | 0 | buyer | True | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_45_test2_evidence_case_E_evidence_tool_chronicles.jsonl |
| 46 | E | evidence_tool | 0 | 0 | 0 | undetermined | False | 2 | False | logs\simulation_6_SYNTHETIC_supplier_dispute_pilot\batch_20261126_005647_672539\run_46_test2_evidence_case_E_evidence_tool_chronicles.jsonl |

All outputs are synthetic. Provider/model: buyer Gemini gemini-3.8-flash; supplier Gemini gemini-3.8-flash.

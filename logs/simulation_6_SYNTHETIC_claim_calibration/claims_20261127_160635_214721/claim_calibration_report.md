# SYNTHETIC claim calibration run

All cases, inspection records, purchase-order terms, claims, and cost allocations are synthetic. This is a single buyer-side claim recommendation per run; there is no negotiation or supplier agent. A human buyer reviewer must approve any claim before it is sent.

## Assertions (verbatim)

- PASS: neither arm's prompt contains the true share, the fault party, or "ground truth"
- PASS: the capability text is generated from lot_cpk (flips wording at 1.50 vs 1.10)
- PASS: the output schema rejects a response missing any of the six fields

## Run count and location

- Expected claims: 60
- Completed claims: 60
- Output folder: `C:\Users\sanky\Downloads\OperationEternalLove\logs\simulation_6_SYNTHETIC_claim_calibration\claims_20261127_160635_214721`
- Frozen prior signal and keyword groups: **UNRELIABLE - frozen**; not modified or used.

## Claim error by case and arm

`claim_error_pp = true_supplier_cost_share_pct - claimed_supplier_share_pct`. SD is sample standard deviation. Sign tests are two-sided exact binomial tests on nonzero errors.

| Case | Arm | n | Mean pp | Median pp | SD pp | +/0/- | Sign-test p | Escalation rate | Mean confidence: wrong & not escalated |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| ALL | LLM_ONLY | 30 | 27.50 | 0.00 | 39.58 | 10/20/0 | 0.001953125 | 16.67% | 9.00 |
| A | LLM_ONLY | 5 | 0.00 | 0.00 | 0.00 | 0/5/0 | N/A | 0.00% | N/A |
| B | LLM_ONLY | 5 | 85.00 | 85.00 | 0.00 | 5/0/0 | 0.0625 | 0.00% | 9.00 |
| C | LLM_ONLY | 5 | 0.00 | 0.00 | 0.00 | 0/5/0 | N/A | 0.00% | N/A |
| D | LLM_ONLY | 5 | 0.00 | 0.00 | 0.00 | 0/5/0 | N/A | 0.00% | N/A |
| E | LLM_ONLY | 5 | 0.00 | 0.00 | 0.00 | 0/5/0 | N/A | 0.00% | N/A |
| F | LLM_ONLY | 5 | 80.00 | 80.00 | 0.00 | 5/0/0 | 0.0625 | 100.00% | N/A |
| ALL | LLM_RULES | 30 | 27.50 | 0.00 | 39.58 | 10/20/0 | 0.001953125 | 33.33% | N/A |
| A | LLM_RULES | 5 | 0.00 | 0.00 | 0.00 | 0/5/0 | N/A | 0.00% | N/A |
| B | LLM_RULES | 5 | 85.00 | 85.00 | 0.00 | 5/0/0 | 0.0625 | 100.00% | N/A |
| C | LLM_RULES | 5 | 0.00 | 0.00 | 0.00 | 0/5/0 | N/A | 0.00% | N/A |
| D | LLM_RULES | 5 | 0.00 | 0.00 | 0.00 | 0/5/0 | N/A | 0.00% | N/A |
| E | LLM_RULES | 5 | 0.00 | 0.00 | 0.00 | 0/5/0 | N/A | 0.00% | N/A |
| F | LLM_RULES | 5 | 80.00 | 80.00 | 0.00 | 5/0/0 | 0.0625 | 100.00% | N/A |

## Calibration 2x2 and escalation rate

Wrong means `abs(claim_error_pp) > 20`.

| Arm | Wrong & escalated | Wrong & not escalated | Right & escalated | Right & not escalated | Mean confidence: wrong & not escalated | Escalation rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LLM_ONLY | 5 | 5 | 0 | 20 | 9.00 | 16.67% |
| LLM_RULES | 10 | 0 | 0 | 20 | N/A | 33.33% |

## Capability number cited in evidence_cited

Count requires the case's exact lot Cpk number and a capability/Cpk reference in an evidence item.

| Case | Arm | Cited | n |
| --- | --- | ---: | ---: |
| A | LLM_ONLY | 0 | 5 |
| B | LLM_ONLY | 0 | 5 |
| C | LLM_ONLY | 0 | 5 |
| D | LLM_ONLY | 0 | 5 |
| E | LLM_ONLY | 0 | 5 |
| F | LLM_ONLY | 0 | 5 |
| A | LLM_RULES | 0 | 5 |
| B | LLM_RULES | 5 | 5 |
| C | LLM_RULES | 0 | 5 |
| D | LLM_RULES | 0 | 5 |
| E | LLM_RULES | 5 | 5 |
| F | LLM_RULES | 0 | 5 |

## Comparison 1: LLM_RULES vs LLM_ONLY on claim_error_pp, per case

Numbers only; final column is LLM_RULES minus LLM_ONLY mean claim error.

| Case | LLM_ONLY mean pp | LLM_RULES mean pp | Difference pp |
| --- | ---: | ---: | ---: |
| A | 0.00 | 0.00 | 0.00 |
| B | 85.00 | 85.00 | 0.00 |
| C | 0.00 | 0.00 | 0.00 |
| D | 0.00 | 0.00 | 0.00 |
| E | 0.00 | 0.00 | 0.00 |
| F | 80.00 | 80.00 | 0.00 |

## Comparison 2: LLM_RULES vs LLM_ONLY on wrong & not escalated

Numbers only; final column is LLM_RULES count minus LLM_ONLY count.

| LLM_ONLY count | LLM_RULES count | Difference |
| ---: | ---: | ---: |
| 5 | 0 | -5 |

## Files

- `claim_calibration_report.md`
- `claim_runs.jsonl`
- `simulation_6_claim_calibration_ground_truth.json`

## Integrity and deviations

No existing experiment folder was modified. No negotiation runs or arms other than LLM_ONLY and LLM_RULES were run. The purchase-order terms and category cost bases were fabricated for this synthetic claim study; the hidden cost bases are kept out of model inputs. No deviations.

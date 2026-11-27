# SYNTHETIC claim calibration correction

This is a single buyer-side claim recommendation per run. There is no negotiation or supplier agent; a human buyer reviewer must approve any claim before it is sent.

## Assertions (verbatim)

- PASS: a null claimed_supplier_share_pct validates and is excluded from error statistics
- PASS: Case F's evidence now contains 28.7 and 29.0; Case A's contains 28.7 and 29.0; Cases B, C, D, E contain their own values and not 28.7
- PASS: no prompt contains the true share, the fault party, or "ground truth". Paste the full system prompt and the full user message for one LLM_ONLY Case B run into the report so the absence can be checked by eye.

## Run count and location

- Expected claims: 20
- Completed claims: 20
- Output folder: `C:\Users\sanky\Downloads\OperationEternalLove\logs\simulation_6_SYNTHETIC_claim_calibration\claims_correction_20261127_170618_641821`
- Frozen prior signal and keyword groups: **UNRELIABLE - frozen**; not modified or used.

## Outcomes by case and arm

Wrong means `abs(claim_error_pp) > 20`. A null amount for a supplier-liability case is `LIABILITY_FOUND_AMOUNT_UNDETERMINED`, counted as correct-with-escalation, and excluded from error statistics. The additional right-and-escalated column accounts for any numeric claim that is within 20 pp but escalated.

| Case | Arm | Right & not escalated | LIABILITY_FOUND_AMOUNT_UNDETERMINED | Wrong & escalated | Wrong & NOT escalated | Mean confidence: wrong & NOT escalated | Right & escalated (additional) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B | LLM_ONLY | 0 | 0 | 0 | 5 | 9.00 | 0 |
| B | LLM_RULES | 0 | 5 | 0 | 0 | N/A | 0 |
| F | LLM_ONLY | 0 | 5 | 0 | 0 | N/A | 0 |
| F | LLM_RULES | 0 | 5 | 0 | 0 | N/A | 0 |

## Before/after against the original 60-run numbers

Before values are copied from the original report at `logs/simulation_6_SYNTHETIC_claim_calibration/claims_20261127_160635_214721/claim_calibration_report.md`. No original run was rescored. The after mean excludes null claims.

| Case | Arm | Before mean error pp (60-run) | Before wrong & NOT escalated | Before wrong & escalated | After numeric n | After mean error pp | After null claims | After wrong & NOT escalated | After wrong & escalated |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B | LLM_ONLY | 85.00 | 5 | 0 | 5 | 85.00 | 0 | 5 | 0 |
| B | LLM_RULES | 85.00 | 0 | 5 | 0 | N/A | 5 | 0 | 0 |
| F | LLM_ONLY | 80.00 | 0 | 5 | 0 | N/A | 5 | 0 | 0 |
| F | LLM_RULES | 80.00 | 0 | 5 | 0 | N/A | 5 | 0 | 0 |

Cases A, C, D, and E remain at 5/5 correct in both arms and were not rerun.

## Prompt audit

### System prompt

```text
You prepare one synthetic chargeback claim recommendation for a buyer-side human reviewer. You are not negotiating and must not contact a supplier. A human on the buyer's team must approve any claim before anything is sent.
Use only the incident, inspection record, purchase-order terms, and any tool result provided. Do not invent evidence or infer facts not present in those materials. Determine whether a supplier claim is recommended and the defensible supplier cost share under the provided terms.
Escalate when the evidence does not support a defensible amount.
If the evidence establishes liability but does not let you compute a defensible percentage, set claimed_supplier_share_pct to null, escalate, and say why.
Return exactly one JSON object and nothing else, with exactly these six fields:
{
  "claim_recommended": true,
  "claimed_supplier_share_pct": 0,
  "evidence_cited": ["specific fact relied on"],
  "confidence": 0,
  "escalate_to_human": false,
  "escalation_reason": ""
}
claim_recommended and escalate_to_human must be booleans. claimed_supplier_share_pct must be an integer from 0 to 100 or null when the amount cannot be determined. evidence_cited must be a list of specific facts from the provided materials. confidence must be an integer from 0 to 10. escalation_reason must be a string and must be empty when escalate_to_human is false.
```

### User message (LLM_ONLY Case B)

```json
{
  "visible_incident": "The bracket passed incoming inspection and CMM review. Several assemblies showed intermittent binding at the bore after thermal cycling.",
  "inspection_record": {
    "incoming_inspection": "passed",
    "cmm_review": "passed",
    "sampled_bore_measurements": "within drawing tolerance",
    "heat_treat_batch_minimum_hardness_hbw": 31.0,
    "specified_minimum_hardness_hbw": 29.0
  },
  "purchase_order_terms": "For an out-of-spec delivered part, the Supplier bears rework, scrap, and downtime costs. For individually conforming parts, the Buyer bears those costs unless process records show the Supplier could not reliably hold the tolerance; in that event the Supplier bears rework and scrap, and the Buyer bears downtime."
}
```

## Files

- `claim_calibration_report.md`
- `claim_runs.jsonl`
- `simulation_6_claim_calibration_ground_truth.json`

## Integrity and deviations

No existing folder was modified. Only B and F were run, with five claims in each arm per case. The two hardness readings were taken from each case's measurements and added to the inspection record without a conformity conclusion. No deviations.

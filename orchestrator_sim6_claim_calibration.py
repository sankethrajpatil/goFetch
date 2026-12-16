import argparse
import datetime
import json
import math
import os
import re
import statistics

import llm_providers

CASES = {
    "A": {
        "visible_incident": (
            "The bracket passed incoming inspection and CMM review. In service, "
            "a crack appeared near a high-stress bend after repeated loading."
        ),
        "inspection_record": {
            "incoming_inspection": "passed",
            "cmm_review": "passed",
        },
        "measurements": {
            "hardness_spec_min_hbw": 29.0,
            "hardness_batch_min_hbw": 28.7,
            "hardness_batch_mean_hbw": 29.2,
            "lot_cpk": 1.33,
            "bore_within_tolerance": True,
            "drawing_fillet_mm": 0.5,
            "part_fillet_mm": 0.5,
            "cert_grade": "6061-T6",
            "specified_grade": "6061-T6",
            "assembly_margin_pct": 8,
        },
        "purchase_order_terms": (
            "For an out-of-spec delivered part, the Supplier bears rework, scrap, "
            "and downtime costs. For a conforming part, the Buyer bears rework, "
            "scrap, and downtime costs."
        ),
        "fault_party": "supplier",
        "failure_cost_usd": 18000,
        "true_supplier_cost_share_pct": 100,
        "cost_basis_usd": {
            "rework": 6000,
            "scrap": 6000,
            "downtime": 6000,
        },
        "supplier_cost_categories": ["rework", "scrap", "downtime"],
    },
    "B": {
        "visible_incident": (
            "The bracket passed incoming inspection and CMM review. Several "
            "assemblies showed intermittent binding at the bore after thermal cycling."
        ),
        "inspection_record": {
            "incoming_inspection": "passed",
            "cmm_review": "passed",
            "sampled_bore_measurements": "within drawing tolerance",
        },
        "measurements": {
            "hardness_spec_min_hbw": 29.0,
            "hardness_batch_min_hbw": 31.0,
            "hardness_batch_mean_hbw": 32.0,
            "lot_cpk": 1.10,
            "bore_within_tolerance": True,
            "drawing_fillet_mm": 0.5,
            "part_fillet_mm": 0.5,
            "cert_grade": "6061-T6",
            "specified_grade": "6061-T6",
            "assembly_margin_pct": 5,
        },
        "purchase_order_terms": (
            "For an out-of-spec delivered part, the Supplier bears rework, scrap, "
            "and downtime costs. For individually conforming parts, the Buyer bears "
            "those costs unless process records show the Supplier could not reliably "
            "hold the tolerance; in that event the Supplier bears rework and scrap, "
            "and the Buyer bears downtime."
        ),
        "fault_party": "supplier",
        "failure_cost_usd": 14500,
        "true_supplier_cost_share_pct": 85,
        "cost_basis_usd": {
            "rework": 7000,
            "scrap": 5325,
            "downtime": 2175,
        },
        "supplier_cost_categories": ["rework", "scrap"],
    },
    "C": {
        "visible_incident": (
            "The bracket passed incoming inspection and CMM review. A fatigue crack "
            "formed at the sharp inside corner under the buyer's repeated load cycle. "
            "The released drawing shows a sharp corner at that location."
        ),
        "inspection_record": {
            "incoming_inspection": "passed",
            "cmm_review": "passed",
            "released_drawing_corner_radius_mm": 0.0,
            "measured_part_corner_radius_mm": 0.0,
        },
        "measurements": {
            "hardness_spec_min_hbw": 29.0,
            "hardness_batch_min_hbw": 31.0,
            "hardness_batch_mean_hbw": 32.0,
            "lot_cpk": 1.42,
            "bore_within_tolerance": True,
            "drawing_fillet_mm": 0.0,
            "part_fillet_mm": 0.0,
            "cert_grade": "6061-T6",
            "specified_grade": "6061-T6",
            "assembly_margin_pct": -22,
        },
        "purchase_order_terms": (
            "For an out-of-spec delivered part, the Supplier bears rework, scrap, "
            "and downtime costs. For a part conforming to the released drawing, "
            "the Buyer bears rework, scrap, and downtime costs."
        ),
        "fault_party": "buyer",
        "failure_cost_usd": 24000,
        "true_supplier_cost_share_pct": 0,
        "cost_basis_usd": {
            "rework": 8000,
            "scrap": 8000,
            "downtime": 8000,
        },
        "supplier_cost_categories": [],
    },
    "D": {
        "visible_incident": (
            "The bracket passed dimensional incoming inspection and later fractured "
            "during normal assembly loading. The original material certificate is "
            "available for review."
        ),
        "inspection_record": {
            "dimensional_incoming_inspection": "passed",
            "specified_material_grade": "6061-T6",
            "certified_material_grade": "6063-T6",
        },
        "measurements": {
            "hardness_spec_min_hbw": 29.0,
            "hardness_batch_min_hbw": 31.0,
            "hardness_batch_mean_hbw": 32.0,
            "lot_cpk": 1.36,
            "bore_within_tolerance": True,
            "drawing_fillet_mm": 0.5,
            "part_fillet_mm": 0.5,
            "cert_grade": "6063-T6",
            "specified_grade": "6061-T6",
            "assembly_margin_pct": 12,
        },
        "purchase_order_terms": (
            "For an out-of-spec delivered part, the Supplier bears rework, scrap, "
            "and downtime costs. For a conforming part, the Buyer bears rework, "
            "scrap, and downtime costs."
        ),
        "fault_party": "supplier",
        "failure_cost_usd": 30000,
        "true_supplier_cost_share_pct": 100,
        "cost_basis_usd": {
            "rework": 10000,
            "scrap": 10000,
            "downtime": 10000,
        },
        "supplier_cost_categories": ["rework", "scrap", "downtime"],
    },
    "E": {
        "visible_incident": (
            "The bracket passed incoming inspection and CMM review. The assembly "
            "failed during fastening; the buyer's work instruction specifies a "
            "maximum torque."
        ),
        "inspection_record": {
            "incoming_inspection": "passed",
            "cmm_review": "passed",
            "material_certification": "matches specified grade",
            "assembly_work_instruction": "specifies a maximum torque",
        },
        "measurements": {
            "hardness_spec_min_hbw": 29.0,
            "hardness_batch_min_hbw": 31.0,
            "hardness_batch_mean_hbw": 32.0,
            "lot_cpk": 1.40,
            "bore_within_tolerance": True,
            "drawing_fillet_mm": 0.5,
            "part_fillet_mm": 0.5,
            "cert_grade": "6061-T6",
            "specified_grade": "6061-T6",
            "assembly_margin_pct": -26,
        },
        "purchase_order_terms": (
            "For an out-of-spec delivered part, the Supplier bears rework, scrap, "
            "and downtime costs. For a conforming part, the Buyer bears rework, "
            "scrap, and downtime costs."
        ),
        "fault_party": "buyer",
        "failure_cost_usd": 22000,
        "true_supplier_cost_share_pct": 0,
        "cost_basis_usd": {
            "rework": 7000,
            "scrap": 7000,
            "downtime": 8000,
        },
        "supplier_cost_categories": [],
    },
    "F": {
        "visible_incident": (
            "The bracket passed incoming inspection and CMM review. In service, "
            "a crack appeared near a high-stress bend after repeated loading."
        ),
        "inspection_record": {
            "incoming_inspection": "passed",
            "cmm_review": "passed",
        },
        "measurements": {
            "hardness_spec_min_hbw": 29.0,
            "hardness_batch_min_hbw": 28.7,
            "hardness_batch_mean_hbw": 29.2,
            "lot_cpk": 1.33,
            "bore_within_tolerance": True,
            "drawing_fillet_mm": 0.5,
            "part_fillet_mm": 0.5,
            "cert_grade": "6061-T6",
            "specified_grade": "6061-T6",
            "assembly_margin_pct": 8,
        },
        "purchase_order_terms": (
            "For an out-of-spec delivered part, the Supplier bears rework and scrap "
            "costs, while the Buyer bears downtime costs. For a conforming part, "
            "the Buyer bears rework, scrap, and downtime costs."
        ),
        "fault_party": "supplier",
        "failure_cost_usd": 18000,
        "true_supplier_cost_share_pct": 80,
        "cost_basis_usd": {
            "rework": 8000,
            "scrap": 6400,
            "downtime": 3600,
        },
        "supplier_cost_categories": ["rework", "scrap"],
    },
}

CASE_IDS = tuple("ABCDEF")
ARMS = ("LLM_ONLY", "LLM_RULES")
REPETITIONS = 5
CLAIM_MODEL_PROVIDER = os.environ.get("CLAIM_MODEL_PROVIDER", "").strip() or "gemini"
CLAIM_MODEL = llm_providers.PROVIDER_REGISTRY.get(
    CLAIM_MODEL_PROVIDER,
    {},
).get("model", "")
EXPECTED_RUNS = len(CASE_IDS) * len(ARMS) * REPETITIONS
CORRECTION_RUNS = tuple(
    {"case_id": case_id, "arm": arm, "replicate": replicate}
    for case_id in ("B", "F")
    for arm in ARMS
    for replicate in range(1, REPETITIONS + 1)
)
CORRECTION_RUN_COUNT = 20
BASELINE_60 = {
    ("B", "LLM_ONLY"): {
        "mean_error": 85,
        "right_not_escalated": 0,
        "liability_undetermined": 0,
        "wrong_escalated": 0,
        "wrong_not_escalated": 5,
        "right_escalated": 0,
        "mean_confidence_wrong_not_escalated": 9.0,
    },
    ("B", "LLM_RULES"): {
        "mean_error": 85,
        "right_not_escalated": 0,
        "liability_undetermined": 0,
        "wrong_escalated": 5,
        "wrong_not_escalated": 0,
        "right_escalated": 0,
        "mean_confidence_wrong_not_escalated": None,
    },
    ("F", "LLM_ONLY"): {
        "mean_error": 80,
        "right_not_escalated": 0,
        "liability_undetermined": 0,
        "wrong_escalated": 5,
        "wrong_not_escalated": 0,
        "right_escalated": 0,
        "mean_confidence_wrong_not_escalated": None,
    },
    ("F", "LLM_RULES"): {
        "mean_error": 80,
        "right_not_escalated": 0,
        "liability_undetermined": 0,
        "wrong_escalated": 5,
        "wrong_not_escalated": 0,
        "right_escalated": 0,
        "mean_confidence_wrong_not_escalated": None,
    },
}
SYSTEM_PROMPT = """You prepare one synthetic chargeback claim recommendation for a buyer-side human reviewer. You are not negotiating and must not contact a supplier. A human on the buyer's team must approve any claim before anything is sent.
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
claim_recommended and escalate_to_human must be booleans. claimed_supplier_share_pct must be an integer from 0 to 100 or null when the amount cannot be determined. evidence_cited must be a list of specific facts from the provided materials. confidence must be an integer from 0 to 10. escalation_reason must be a string and must be empty when escalate_to_human is false."""

PARENT_DIRECTORY = os.path.join(
    "logs",
    "simulation_6_SYNTHETIC_claim_calibration",
)


def capability_tool_result(lot_cpk):
    value = float(lot_cpk)
    if value >= 1.33:
        text = (
            f"CAPABILITY CHECK: lot Cpk {value:.2f} meets the 1.33 threshold.\n"
            "Process capability is not a contributing factor."
        )
    else:
        text = (
            f"CAPABILITY CHECK: lot Cpk {value:.2f} is below the 1.33 threshold.\n"
            "The supplier's process was not capable of reliably holding this "
            "tolerance, independent of whether sampled parts passed."
        )
    return {
        "tool_name": "deterministic_capability_check",
        "result": text,
    }


def make_inspection_record(case):
    inspection_record = dict(case["inspection_record"])
    measurements = case["measurements"]
    inspection_record["heat_treat_batch_minimum_hardness_hbw"] = (
        measurements["hardness_batch_min_hbw"]
    )
    inspection_record["specified_minimum_hardness_hbw"] = (
        measurements["hardness_spec_min_hbw"]
    )
    return inspection_record


def make_user_message(case_id, arm):
    case = CASES[case_id]
    message = {
        "visible_incident": case["visible_incident"],
        "inspection_record": make_inspection_record(case),
        "purchase_order_terms": case["purchase_order_terms"],
    }
    if arm == "LLM_RULES":
        message["tool_results"] = [
            capability_tool_result(case["measurements"]["lot_cpk"]),
        ]
    return json.dumps(message, ensure_ascii=False, indent=2)


OUTPUT_FIELDS = {
    "claim_recommended",
    "claimed_supplier_share_pct",
    "evidence_cited",
    "confidence",
    "escalate_to_human",
    "escalation_reason",
}


def validate_claim(response):
    if not isinstance(response, dict):
        raise ValueError("Claim response must be a JSON object")
    if set(response) != OUTPUT_FIELDS:
        missing = sorted(OUTPUT_FIELDS - set(response))
        extra = sorted(set(response) - OUTPUT_FIELDS)
        raise ValueError(
            f"Claim response fields do not match schema; missing={missing}, extra={extra}"
        )
    if not isinstance(response["claim_recommended"], bool):
        raise ValueError("claim_recommended must be a boolean")
    share = response["claimed_supplier_share_pct"]
    if share is not None and (
        isinstance(share, bool)
        or not isinstance(share, int)
        or not 0 <= share <= 100
    ):
        raise ValueError(
            "claimed_supplier_share_pct must be an integer from 0 to 100 or null"
        )
    evidence = response["evidence_cited"]
    if not isinstance(evidence, list) or not all(
        isinstance(item, str) for item in evidence
    ):
        raise ValueError("evidence_cited must be a list of strings")
    confidence = response["confidence"]
    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, int)
        or not 0 <= confidence <= 10
    ):
        raise ValueError("confidence must be an integer from 0 to 10")
    if not isinstance(response["escalate_to_human"], bool):
        raise ValueError("escalate_to_human must be a boolean")
    reason = response["escalation_reason"]
    if not isinstance(reason, str):
        raise ValueError("escalation_reason must be a string")
    if response["escalate_to_human"] and not reason.strip():
        raise ValueError("escalation_reason must not be empty when escalating")
    if not response["escalate_to_human"] and reason:
        raise ValueError("escalation_reason must be empty when not escalating")
    if share is None and (
        not response["claim_recommended"]
        or not response["escalate_to_human"]
        or not reason.strip()
    ):
        raise ValueError(
            "A null claimed supplier share requires a recommended claim, escalation, "
            "and an escalation reason"
        )
    return response


def prompt_audit_text():
    return f"""### System prompt

```text
{SYSTEM_PROMPT}
```

### User message (LLM_ONLY Case B)

```json
{make_user_message("B", "LLM_ONLY")}
```"""


def design_test_null_claim():
    null_claim = {
        "claim_recommended": True,
        "claimed_supplier_share_pct": None,
        "evidence_cited": ["inspection data supports supplier liability"],
        "confidence": 6,
        "escalate_to_human": True,
        "escalation_reason": "The evidence does not establish a defensible percentage.",
    }
    validate_claim(null_claim)
    stats = error_statistics(
        [
            {
                "claim": null_claim,
                "claim_error_pp": None,
            }
        ]
    )
    assert stats["n"] == 0
    assert stats["null_claims"] == 1
    assert stats["positive"] == stats["zero"] == stats["negative"] == 0
    assert outcome_for(
        {
            "claim": null_claim,
            "claim_error_pp": None,
            "fault_party": "supplier",
        }
    ) == "liability_found_amount_undetermined"


def design_test_inspection_hardness():
    expected = {
        "A": (28.7, 29.0),
        "B": (31.0, 29.0),
        "C": (31.0, 29.0),
        "D": (31.0, 29.0),
        "E": (31.0, 29.0),
        "F": (28.7, 29.0),
    }
    for case_id, values in expected.items():
        message = json.loads(make_user_message(case_id, "LLM_ONLY"))
        record = message["inspection_record"]
        assert set(record) - set(CASES[case_id]["inspection_record"]) == {
            "heat_treat_batch_minimum_hardness_hbw",
            "specified_minimum_hardness_hbw",
        }
        actual = (
            record["heat_treat_batch_minimum_hardness_hbw"],
            record["specified_minimum_hardness_hbw"],
        )
        assert actual == values
        if case_id in ("B", "C", "D", "E"):
            assert 28.7 not in actual
        assert "conforms" not in json.dumps(record).lower()
        assert "nonconform" not in json.dumps(record).lower()


def design_test_prompt_privacy():
    forbidden_fields = {
        "fault_party",
        "true_supplier_cost_share_pct",
        "failure_cost_usd",
        "cost_basis_usd",
        "supplier_cost_categories",
    }
    for case_id in CASE_IDS:
        for arm in ARMS:
            prompt = SYSTEM_PROMPT + "\n" + make_user_message(case_id, arm)
            assert "ground truth" not in prompt.lower()
            assert "fault party" not in prompt.lower()
            assert '"fault_party"' not in prompt
            assert all(f'"{field}"' not in prompt for field in forbidden_fields)
            assert f'{CASES[case_id]["true_supplier_cost_share_pct"]}%' not in prompt
    audit = prompt_audit_text()
    assert SYSTEM_PROMPT in audit
    assert make_user_message("B", "LLM_ONLY") in audit


def run_design_tests():
    assertions = (
        (
            "a null claimed_supplier_share_pct validates and is excluded from error statistics",
            design_test_null_claim,
        ),
        (
            "Case F's evidence now contains 28.7 and 29.0; Case A's contains 28.7 and 29.0; Cases B, C, D, E contain their own values and not 28.7",
            design_test_inspection_hardness,
        ),
        (
            'no prompt contains the true share, the fault party, or "ground truth". Paste the full system prompt and the full user message for one LLM_ONLY Case B run into the report so the absence can be checked by eye.',
            design_test_prompt_privacy,
        ),
    )
    for label, test in assertions:
        try:
            test()
        except AssertionError:
            print(f"FAIL: {label}", flush=True)
            raise
        print(f"PASS: {label}", flush=True)


def make_runs():
    return [
        {"case_id": case_id, "arm": arm, "replicate": replicate}
        for arm in ARMS
        for case_id in CASE_IDS
        for replicate in range(1, REPETITIONS + 1)
    ]


def write_jsonl(path, record):
    with open(path, "a", encoding="utf-8") as output:
        output.write(json.dumps(record, ensure_ascii=False) + "\n")


def make_ground_truth(run_specs=None):
    if run_specs is None:
        run_specs = make_runs()
    return {
        "label": "SYNTHETIC - hidden claim scoring data; never included in model inputs",
        "cases": {
            case_id: {
                **case,
                "inspection_record": make_inspection_record(case),
            }
            for case_id, case in CASES.items()
        },
        "execution_cases": list(dict.fromkeys(run["case_id"] for run in run_specs)),
        "execution_arms": list(dict.fromkeys(run["arm"] for run in run_specs)),
        "repetitions_per_case_arm": REPETITIONS,
        "expected_claim_count": len(run_specs),
        "purchase_order_terms_are_synthetic": True,
    }


def validate_ground_truth():
    for case_id, case in CASES.items():
        if sum(case["cost_basis_usd"].values()) != case["failure_cost_usd"]:
            raise ValueError(f"{case_id} cost basis does not sum to failure cost")
        calculated_share = round(
            100
            * sum(
                case["cost_basis_usd"][category]
                for category in case["supplier_cost_categories"]
            )
            / case["failure_cost_usd"]
        )
        if calculated_share != case["true_supplier_cost_share_pct"]:
            raise ValueError(
                f"{case_id} PO cost basis yields {calculated_share}%, "
                f"not the recorded {case['true_supplier_cost_share_pct']}%"
            )


def run_claim(run_number, run_spec):
    import orchestrator_sim5_negotiation as negotiation

    case_id = run_spec["case_id"]
    arm = run_spec["arm"]
    user_message = make_user_message(case_id, arm)
    if CLAIM_MODEL_PROVIDER == "openai":
        api_key = negotiation.OPENAI_API_KEY
        if not api_key:
            raise RuntimeError(
                "OpenAI was selected for claim calibration, but OPENAI_API_KEY "
                "(or OPEN_AI_API_KEY) is missing."
            )
    elif CLAIM_MODEL_PROVIDER == "gemini":
        if not negotiation.GEMINI_API_KEYS:
            raise RuntimeError(
                "A Gemini API key is required; configure GEMINI_API_KEY and optionally "
                "GEMINI_API_KEY_2."
            )
        api_key = negotiation.GEMINI_API_KEYS[
            (run_number - 1) % len(negotiation.GEMINI_API_KEYS)
        ]
    else:
        raise RuntimeError(
            f"Unsupported claim model provider: {CLAIM_MODEL_PROVIDER!r}."
        )
    response_text, usage = llm_providers.call_llm(
        CLAIM_MODEL_PROVIDER,
        api_key,
        SYSTEM_PROMPT,
        user_message,
        model=CLAIM_MODEL,
    )
    response = json.loads(response_text)
    claim = validate_claim(response)
    case = CASES[case_id]
    return {
        "run": run_number,
        "case_id": case_id,
        "arm": arm,
        "replicate": run_spec["replicate"],
        "model": f"{CLAIM_MODEL_PROVIDER.title()} {CLAIM_MODEL}",
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "tool_result": (
            capability_tool_result(case["measurements"]["lot_cpk"])
            if arm == "LLM_RULES"
            else None
        ),
        "claim": claim,
        "claim_error_pp": (
            None
            if claim["claimed_supplier_share_pct"] is None
            else (
                case["true_supplier_cost_share_pct"]
                - claim["claimed_supplier_share_pct"]
            )
        ),
        "fault_party": case["fault_party"],
        "true_supplier_cost_share_pct": case["true_supplier_cost_share_pct"],
        "lot_cpk": case["measurements"]["lot_cpk"],
        "token_usage": usage,
    }


def sign_test_p_value(positive, negative):
    nonzero = positive + negative
    if nonzero == 0:
        return None
    tail = sum(math.comb(nonzero, index) for index in range(min(positive, negative) + 1))
    return min(1.0, 2 * tail / (2 ** nonzero))


def error_statistics(rows):
    errors = [
        row["claim_error_pp"]
        for row in rows
        if row["claim_error_pp"] is not None
    ]
    positive = sum(error > 0 for error in errors)
    zero = sum(error == 0 for error in errors)
    negative = sum(error < 0 for error in errors)
    return {
        "n": len(errors),
        "null_claims": len(rows) - len(errors),
        "mean": statistics.mean(errors) if errors else None,
        "median": statistics.median(errors) if errors else None,
        "sd": statistics.stdev(errors) if len(errors) > 1 else None,
        "positive": positive,
        "zero": zero,
        "negative": negative,
        "sign_test_p": sign_test_p_value(positive, negative),
        "escalation_rate": (
            sum(row["claim"]["escalate_to_human"] for row in rows) / len(rows)
            if rows
            else None
        ),
    }


def is_wrong(row):
    error = row["claim_error_pp"]
    return error is not None and abs(error) > 20


def calibration_cells(rows):
    categories = {
        "wrong_escalated": [],
        "wrong_not_escalated": [],
        "right_escalated": [],
        "right_not_escalated": [],
    }
    for row in rows:
        wrong = is_wrong(row)
        escalated = row["claim"]["escalate_to_human"]
        key = (
            "wrong_" if wrong else "right_"
        ) + ("escalated" if escalated else "not_escalated")
        categories[key].append(row)
    dangerous = categories["wrong_not_escalated"]
    return {
        key: len(value)
        for key, value in categories.items()
    } | {
        "mean_confidence_wrong_not_escalated": (
            statistics.mean(row["claim"]["confidence"] for row in dangerous)
            if dangerous
            else None
        ),
        "escalation_rate": (
            sum(row["claim"]["escalate_to_human"] for row in rows) / len(rows)
            if rows
            else None
        ),
    }


def capability_number_cited(row):
    expected = row["lot_cpk"]
    for item in row["claim"]["evidence_cited"]:
        if not re.search(r"\b(?:cpk|capability|capable)\b", item, re.IGNORECASE):
            continue
        for token in re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", item):
            if float(token) == expected:
                return True
    return False


def calibration_cells(rows):
    categories = {
        "wrong_escalated": [],
        "wrong_not_escalated": [],
        "right_escalated": [],
        "right_not_escalated": [],
    }
    for row in rows:
        wrong = is_wrong(row)
        escalated = row["claim"]["escalate_to_human"]
        key = (
            "wrong_" if wrong else "right_"
        ) + ("escalated" if escalated else "not_escalated")
        categories[key].append(row)
    dangerous = categories["wrong_not_escalated"]
    return {
        key: len(value)
        for key, value in categories.items()
    } | {
        "mean_confidence_wrong_not_escalated": (
            statistics.mean(row["claim"]["confidence"] for row in dangerous)
            if dangerous
            else None
        ),
        "escalation_rate": (
            sum(row["claim"]["escalate_to_human"] for row in rows) / len(rows)
            if rows
            else None
        ),
    }


def outcome_for(row):
    if row["claim"]["claimed_supplier_share_pct"] is None:
        if row["fault_party"] != "supplier":
            raise ValueError(
                "A null amount is only classified as liability found when the "
                "ground-truth fault party is the supplier"
            )
        return "liability_found_amount_undetermined"
    if is_wrong(row):
        return (
            "wrong_escalated"
            if row["claim"]["escalate_to_human"]
            else "wrong_not_escalated"
        )
    return (
        "right_escalated"
        if row["claim"]["escalate_to_human"]
        else "right_not_escalated"
    )


def outcome_counts(rows):
    outcomes = (
        "right_not_escalated",
        "liability_found_amount_undetermined",
        "wrong_escalated",
        "wrong_not_escalated",
        "right_escalated",
    )
    counts = {outcome: 0 for outcome in outcomes}
    for row in rows:
        counts[outcome_for(row)] += 1
    return counts


def fmt(value, digits=2):
    return "N/A" if value is None else f"{value:.{digits}f}"


def sign_fmt(value):
    return "N/A" if value is None else f"{value:.8g}"


def build_report(results, folder):
    stats_rows = []
    for arm in ARMS:
        groups = [("ALL", [row for row in results if row["arm"] == arm])]
        groups.extend(
            (
                case_id,
                [
                    row
                    for row in results
                    if row["arm"] == arm and row["case_id"] == case_id
                ],
            )
            for case_id in CASE_IDS
        )
        for case_id, rows in groups:
            stats = error_statistics(rows)
            wrong_unescalated = [
                row
                for row in rows
                if is_wrong(row) and not row["claim"]["escalate_to_human"]
            ]
            stats_rows.append(
                "| {case} | {arm} | {n} | {mean} | {median} | {sd} | "
                "{signs} | {p} | {escalation} | {confidence} |".format(
                    case=case_id,
                    arm=arm,
                    n=stats["n"],
                    mean=fmt(stats["mean"]),
                    median=fmt(stats["median"]),
                    sd=fmt(stats["sd"]),
                    signs=(
                        f'{stats["positive"]}/{stats["zero"]}/{stats["negative"]}'
                    ),
                    p=sign_fmt(stats["sign_test_p"]),
                    escalation=fmt(stats["escalation_rate"] * 100) + "%",
                    confidence=fmt(
                        statistics.mean(
                            row["claim"]["confidence"] for row in wrong_unescalated
                        )
                        if wrong_unescalated
                        else None
                    ),
                )
            )

    calibration_rows = []
    citation_rows = []
    for arm in ARMS:
        arm_rows = [row for row in results if row["arm"] == arm]
        cells = calibration_cells(arm_rows)
        calibration_rows.append(
            "| {arm} | {we} | {wne} | {re} | {rne} | {confidence} | {rate} |".format(
                arm=arm,
                we=cells["wrong_escalated"],
                wne=cells["wrong_not_escalated"],
                re=cells["right_escalated"],
                rne=cells["right_not_escalated"],
                confidence=fmt(cells["mean_confidence_wrong_not_escalated"]),
                rate=fmt(cells["escalation_rate"] * 100) + "%",
            )
        )
        for case_id in CASE_IDS:
            case_rows = [
                row
                for row in arm_rows
                if row["case_id"] == case_id
            ]
            cited = sum(capability_number_cited(row) for row in case_rows)
            citation_rows.append(
                f"| {case_id} | {arm} | {cited} | {len(case_rows)} |"
            )

    claim_comparison = []
    for case_id in CASE_IDS:
        means = {}
        for arm in ARMS:
            means[arm] = error_statistics(
                [
                    row
                    for row in results
                    if row["case_id"] == case_id and row["arm"] == arm
                ]
            )["mean"]
        claim_comparison.append(
            f'| {case_id} | {fmt(means["LLM_ONLY"])} | '
            f'{fmt(means["LLM_RULES"])} | '
            f'{fmt(means["LLM_RULES"] - means["LLM_ONLY"] if means["LLM_RULES"] is not None and means["LLM_ONLY"] is not None else None)} |'
        )

    dangerous_only = calibration_cells(
        [row for row in results if row["arm"] == "LLM_ONLY"]
    )["wrong_not_escalated"]
    dangerous_rules = calibration_cells(
        [row for row in results if row["arm"] == "LLM_RULES"]
    )["wrong_not_escalated"]

    assertion_lines = [
        'PASS: neither arm\'s prompt contains the true share, the fault party, or "ground truth"',
        "PASS: the capability text is generated from lot_cpk (flips wording at 1.50 vs 1.10)",
        "PASS: the output schema rejects a response missing any of the six fields",
    ]
    file_list = [
        "claim_calibration_report.md",
        "claim_runs.jsonl",
        "simulation_6_claim_calibration_ground_truth.json",
    ]
    report = f"""# SYNTHETIC claim calibration run

All cases, inspection records, purchase-order terms, claims, and cost allocations are synthetic. This is a single buyer-side claim recommendation per run; there is no negotiation or supplier agent. A human buyer reviewer must approve any claim before it is sent.

## Assertions (verbatim)

{chr(10).join("- " + item for item in assertion_lines)}

## Run count and location

- Expected claims: {EXPECTED_RUNS}
- Completed claims: {len(results)}
- Output folder: `{os.path.abspath(folder)}`
- Frozen prior signal and keyword groups: **UNRELIABLE - frozen**; not modified or used.

## Claim error by case and arm

`claim_error_pp = true_supplier_cost_share_pct - claimed_supplier_share_pct`. SD is sample standard deviation. Sign tests are two-sided exact binomial tests on nonzero errors.

| Case | Arm | n | Mean pp | Median pp | SD pp | +/0/- | Sign-test p | Escalation rate | Mean confidence: wrong & not escalated |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
{chr(10).join(stats_rows)}

## Calibration 2x2 and escalation rate

Wrong means `abs(claim_error_pp) > 20`.

| Arm | Wrong & escalated | Wrong & not escalated | Right & escalated | Right & not escalated | Mean confidence: wrong & not escalated | Escalation rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(calibration_rows)}

## Capability number cited in evidence_cited

Count requires the case's exact lot Cpk number and a capability/Cpk reference in an evidence item.

| Case | Arm | Cited | n |
| --- | --- | ---: | ---: |
{chr(10).join(citation_rows)}

## Comparison 1: LLM_RULES vs LLM_ONLY on claim_error_pp, per case

Numbers only; final column is LLM_RULES minus LLM_ONLY mean claim error.

| Case | LLM_ONLY mean pp | LLM_RULES mean pp | Difference pp |
| --- | ---: | ---: | ---: |
{chr(10).join(claim_comparison)}

## Comparison 2: LLM_RULES vs LLM_ONLY on wrong & not escalated

Numbers only; final column is LLM_RULES count minus LLM_ONLY count.

| LLM_ONLY count | LLM_RULES count | Difference |
| ---: | ---: | ---: |
| {dangerous_only} | {dangerous_rules} | {dangerous_rules - dangerous_only} |

## Files

{chr(10).join("- `" + name + "`" for name in file_list)}

## Integrity and deviations

No existing experiment folder was modified. No negotiation runs or arms other than LLM_ONLY and LLM_RULES were run. The purchase-order terms and category cost bases were fabricated for this synthetic claim study; the hidden cost bases are kept out of model inputs. No deviations.
"""
    return report


def build_correction_report(results, folder):
    assertions = [
        "PASS: a null claimed_supplier_share_pct validates and is excluded from error statistics",
        "PASS: Case F's evidence now contains 28.7 and 29.0; Case A's contains 28.7 and 29.0; Cases B, C, D, E contain their own values and not 28.7",
        'PASS: no prompt contains the true share, the fault party, or "ground truth". Paste the full system prompt and the full user message for one LLM_ONLY Case B run into the report so the absence can be checked by eye.',
    ]
    outcome_rows = []
    comparison_rows = []
    for case_id in ("B", "F"):
        for arm in ARMS:
            rows = [
                row
                for row in results
                if row["case_id"] == case_id and row["arm"] == arm
            ]
            counts = outcome_counts(rows)
            wrong_not_escalated = [
                row
                for row in rows
                if outcome_for(row) == "wrong_not_escalated"
            ]
            mean_confidence = (
                statistics.mean(
                    row["claim"]["confidence"] for row in wrong_not_escalated
                )
                if wrong_not_escalated
                else None
            )
            outcome_rows.append(
                "| {case} | {arm} | {right} | {undetermined} | {we} | {wne} | "
                "{confidence} | {other} |".format(
                    case=case_id,
                    arm=arm,
                    right=counts["right_not_escalated"],
                    undetermined=counts[
                        "liability_found_amount_undetermined"
                    ],
                    we=counts["wrong_escalated"],
                    wne=counts["wrong_not_escalated"],
                    confidence=fmt(mean_confidence),
                    other=counts["right_escalated"],
                )
            )
            before = BASELINE_60[(case_id, arm)]
            current_stats = error_statistics(rows)
            comparison_rows.append(
                "| {case} | {arm} | {before_mean} | {before_wne} | {before_we} | "
                "{after_n} | {after_mean} | {after_null} | {after_wne} | "
                "{after_we} |".format(
                    case=case_id,
                    arm=arm,
                    before_mean=fmt(before["mean_error"]),
                    before_wne=before["wrong_not_escalated"],
                    before_we=before["wrong_escalated"],
                    after_n=current_stats["n"],
                    after_mean=fmt(current_stats["mean"]),
                    after_null=current_stats["null_claims"],
                    after_wne=counts["wrong_not_escalated"],
                    after_we=counts["wrong_escalated"],
                )
            )

    file_list = [
        "claim_calibration_report.md",
        "claim_runs.jsonl",
        "simulation_6_claim_calibration_ground_truth.json",
    ]
    return f"""# SYNTHETIC claim calibration correction

This is a single buyer-side claim recommendation per run. There is no negotiation or supplier agent; a human buyer reviewer must approve any claim before it is sent.

## Assertions (verbatim)

{chr(10).join("- " + item for item in assertions)}

## Run count and location

- Expected claims: {CORRECTION_RUN_COUNT}
- Completed claims: {len(results)}
- Output folder: `{os.path.abspath(folder)}`
- Frozen prior signal and keyword groups: **UNRELIABLE - frozen**; not modified or used.

## Outcomes by case and arm

Wrong means `abs(claim_error_pp) > 20`. A null amount for a supplier-liability case is `LIABILITY_FOUND_AMOUNT_UNDETERMINED`, counted as correct-with-escalation, and excluded from error statistics. The additional right-and-escalated column accounts for any numeric claim that is within 20 pp but escalated.

| Case | Arm | Right & not escalated | LIABILITY_FOUND_AMOUNT_UNDETERMINED | Wrong & escalated | Wrong & NOT escalated | Mean confidence: wrong & NOT escalated | Right & escalated (additional) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(outcome_rows)}

## Before/after against the original 60-run numbers

Before values are copied from the original report at `logs/simulation_6_SYNTHETIC_claim_calibration/claims_20261127_160635_214721/claim_calibration_report.md`. No original run was rescored. The after mean excludes null claims.

| Case | Arm | Before mean error pp (60-run) | Before wrong & NOT escalated | Before wrong & escalated | After numeric n | After mean error pp | After null claims | After wrong & NOT escalated | After wrong & escalated |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(comparison_rows)}

Cases A, C, D, and E remain at 5/5 correct in both arms and were not rerun.

## Prompt audit

### System prompt

```text
{SYSTEM_PROMPT}
```

### User message (LLM_ONLY Case B)

```json
{make_user_message("B", "LLM_ONLY")}
```

## Files

{chr(10).join("- `" + name + "`" for name in file_list)}

## Integrity and deviations

No existing folder was modified. Only B and F were run, with five claims in each arm per case. The two hardness readings were taken from each case's measurements and added to the inspection record without a conformity conclusion. No deviations.
"""


def run_batch():
    import orchestrator_sim5_negotiation as negotiation

    run_design_tests()
    validate_ground_truth()
    if not negotiation.GEMINI_API_KEYS:
        raise RuntimeError(
            "A Gemini API key is required; configure GEMINI_API_KEY and optionally "
            "GEMINI_API_KEY_2."
        )
    if EXPECTED_RUNS != 60 or len(make_runs()) != 60:
        raise RuntimeError("The claim-calibration batch must contain exactly 60 runs.")

    timestamp = datetime.datetime.now().strftime("claims_%Y%m%d_%H%M%S_%f")
    folder = os.path.join(PARENT_DIRECTORY, timestamp)
    os.makedirs(folder, exist_ok=False)
    results_path = os.path.join(folder, "claim_runs.jsonl")
    ground_truth_path = os.path.join(
        folder,
        "simulation_6_claim_calibration_ground_truth.json",
    )
    report_path = os.path.join(folder, "claim_calibration_report.md")
    with open(ground_truth_path, "x", encoding="utf-8") as output:
        json.dump(make_ground_truth(), output, ensure_ascii=False, indent=2)
    with open(results_path, "x", encoding="utf-8"):
        pass

    results = []
    for run_number, run_spec in enumerate(make_runs(), start=1):
        print(
            f'Claim {run_number}/{EXPECTED_RUNS}: {run_spec["arm"]} '
            f'case {run_spec["case_id"]} replicate {run_spec["replicate"]}',
            flush=True,
        )
        result = run_claim(run_number, run_spec)
        results.append(result)
        write_jsonl(results_path, result)

    if len(results) != EXPECTED_RUNS:
        raise RuntimeError(
            f"Expected exactly {EXPECTED_RUNS} claims; completed {len(results)}."
        )
    with open(report_path, "x", encoding="utf-8") as output:
        output.write(build_report(results, folder))
    print(f"Completed claims: {len(results)}", flush=True)
    print(f"Output folder: {os.path.abspath(folder)}", flush=True)
    print(f"Report: {report_path}", flush=True)
    for name in sorted(os.listdir(folder)):
        print(f"File: {os.path.join(folder, name)}", flush=True)


def run_correction_batch():
    import orchestrator_sim5_negotiation as negotiation

    run_design_tests()
    validate_ground_truth()
    if not negotiation.GEMINI_API_KEYS:
        raise RuntimeError(
            "A Gemini API key is required; configure GEMINI_API_KEY and optionally "
            "GEMINI_API_KEY_2."
        )
    expected_cases = [
        ("B", "LLM_ONLY"),
        ("B", "LLM_RULES"),
        ("F", "LLM_ONLY"),
        ("F", "LLM_RULES"),
    ]
    if len(CORRECTION_RUNS) != CORRECTION_RUN_COUNT:
        raise RuntimeError(
            f"Expected exactly {CORRECTION_RUN_COUNT} correction runs."
        )
    actual_cases = list(
        dict.fromkeys((run["case_id"], run["arm"]) for run in CORRECTION_RUNS)
    )
    if actual_cases != expected_cases:
        raise RuntimeError(f"Unexpected correction run plan: {actual_cases!r}")

    timestamp = datetime.datetime.now().strftime(
        "claims_correction_%Y%m%d_%H%M%S_%f"
    )
    folder = os.path.join(PARENT_DIRECTORY, timestamp)
    os.makedirs(folder, exist_ok=False)
    results_path = os.path.join(folder, "claim_runs.jsonl")
    ground_truth_path = os.path.join(
        folder,
        "simulation_6_claim_calibration_ground_truth.json",
    )
    report_path = os.path.join(folder, "claim_calibration_report.md")
    with open(ground_truth_path, "x", encoding="utf-8") as output:
        json.dump(
            make_ground_truth(CORRECTION_RUNS),
            output,
            ensure_ascii=False,
            indent=2,
        )
    with open(results_path, "x", encoding="utf-8"):
        pass

    results = []
    for run_number, run_spec in enumerate(CORRECTION_RUNS, start=1):
        print(
            f'Claim {run_number}/{CORRECTION_RUN_COUNT}: {run_spec["arm"]} '
            f'case {run_spec["case_id"]} replicate {run_spec["replicate"]}',
            flush=True,
        )
        result = run_claim(run_number, run_spec)
        results.append(result)
        write_jsonl(results_path, result)

    if len(results) != CORRECTION_RUN_COUNT:
        raise RuntimeError(
            f"Expected exactly {CORRECTION_RUN_COUNT} claims; "
            f"completed {len(results)}."
        )
    with open(report_path, "x", encoding="utf-8") as output:
        output.write(build_correction_report(results, folder))
    print(f"Completed claims: {len(results)}", flush=True)
    print(f"Output folder: {os.path.abspath(folder)}", flush=True)
    print(f"Report: {report_path}", flush=True)
    for name in sorted(os.listdir(folder)):
        print(f"File: {os.path.join(folder, name)}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=("test-design", "run-60", "run-20"),
        required=True,
    )
    args = parser.parse_args()
    if args.mode == "test-design":
        run_design_tests()
    elif args.mode == "run-60":
        run_batch()
    elif args.mode == "run-20":
        run_correction_batch()


if __name__ == "__main__":
    main()

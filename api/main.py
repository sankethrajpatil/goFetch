import json
import threading
import uuid
from dataclasses import dataclass
from typing import Any, Literal

from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

from research import orchestrator_sim6_claim_calibration as calibration
from llm_providers import call_llm


class CaseSubmission(BaseModel):
    visible_incident: str = Field(
        min_length=1,
        description="What failed in service, described in plain language.",
    )
    inspection_record: dict[str, Any] = Field(
        min_length=1,
        description="Inspection results and what was checked before delivery.",
    )
    purchase_order_terms: str = Field(
        min_length=1,
        description="Purchase-order language relevant to supplier responsibility.",
    )
    evidence: list[str] = Field(
        min_length=1,
        description="Supporting facts, records, or measurements for the claim.",
    )
    model_provider: Literal["openai", "anthropic", "gemini"] = Field(
        description="LLM provider used to review the case.",
    )


class ClaimOutput(BaseModel):
    claim_recommended: bool = Field(
        description="Whether the model recommends pursuing a supplier claim.",
    )
    claimed_supplier_share_pct: int | None = Field(
        description="Recommended supplier share of failure costs, or null.",
    )
    evidence_cited: list[str] = Field(
        description="Submitted evidence supporting the recommendation.",
    )
    confidence: int = Field(
        ge=0,
        le=10,
        description="Model confidence from 0 (low) to 10 (high).",
    )
    escalate_to_human: bool = Field(
        description="Whether the model recommends human review before proceeding.",
    )
    escalation_reason: str = Field(
        description="Reason for escalation, or an empty string when not escalated.",
    )


class CaseCreated(BaseModel):
    case_id: str
    status: Literal["pending_human_approval"]
    claim_url: str
    sent: Literal[False] = False


class ApprovalRequest(BaseModel):
    approved_by: str = Field(min_length=1)


class ApprovalResponse(BaseModel):
    case_id: str
    status: Literal["approved"]
    approved_by: str
    sent: Literal[False] = False


@dataclass
class CaseState:
    claim: ClaimOutput
    approved_by: str | None = None


CASES: dict[str, CaseState] = {}
CASES_LOCK = threading.Lock()

app = FastAPI(
    title="goFetch Claim API",
    description=(
        "Review supplier-part failure cases and return claim recommendations "
        "for human review. This API does not contact suppliers or send claims."
    ),
)


@app.post(
    "/cases",
    summary="Create a claim recommendation",
    description=(
        "Submit incident, inspection, purchase-order, and evidence details. "
        "Provide the selected model provider's API key in `X-Model-Api-Key`. "
        "The key is used for this request only and is not stored."
    ),
    status_code=status.HTTP_201_CREATED,
    response_model=CaseCreated,
)
def create_case(
    submission: CaseSubmission,
    api_key: str = Header(
        ...,
        alias="X-Model-Api-Key",
        min_length=1,
        description="API key for the provider selected in the request body.",
    ),
) -> CaseCreated:
    user_message = json.dumps(
        {
            "visible_incident": submission.visible_incident,
            "inspection_record": submission.inspection_record,
            "purchase_order_terms": submission.purchase_order_terms,
            "evidence": submission.evidence,
        },
        ensure_ascii=False,
        indent=2,
    )
    try:
        response_text, _ = call_llm(
            submission.model_provider,
            api_key,
            calibration.SYSTEM_PROMPT,
            user_message,
        )
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error
    try:
        claim_data = json.loads(response_text)
    except json.JSONDecodeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{submission.model_provider} returned a claim that is not valid JSON.",
        ) from error
    if not isinstance(claim_data, dict):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{submission.model_provider} returned a claim that is not a JSON object.",
        )
    try:
        calibration.validate_claim(claim_data)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{submission.model_provider} returned an invalid claim: {error}",
        ) from error
    claim = ClaimOutput.model_validate(claim_data)
    case_id = str(uuid.uuid4())
    with CASES_LOCK:
        CASES[case_id] = CaseState(claim=claim)
    return CaseCreated(
        case_id=case_id,
        status="pending_human_approval",
        claim_url=f"/cases/{case_id}/claim",
    )


@app.get(
    "/cases/{case_id}/claim",
    summary="Get a claim recommendation",
    description="Retrieve the recommendation associated with a previously submitted case.",
    response_model=ClaimOutput,
)
def get_claim(case_id: str) -> ClaimOutput:
    with CASES_LOCK:
        case = CASES.get(case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found.")
    return case.claim


@app.post(
    "/cases/{case_id}/approve",
    summary="Record human approval",
    description=(
        "Record who approved a recommendation. This records a review decision "
        "only; it does not send or file the claim."
    ),
    response_model=ApprovalResponse,
)
def approve_case(case_id: str, approval: ApprovalRequest) -> ApprovalResponse:
    approved_by = approval.approved_by.strip()
    if not approved_by:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="approved_by must not be blank.",
        )
    with CASES_LOCK:
        case = CASES.get(case_id)
        if case is None:
            raise HTTPException(status_code=404, detail="Case not found.")
        case.approved_by = approved_by
    return ApprovalResponse(
        case_id=case_id,
        status="approved",
        approved_by=approved_by,
    )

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
    visible_incident: str = Field(min_length=1)
    inspection_record: dict[str, Any] = Field(min_length=1)
    purchase_order_terms: str = Field(min_length=1)
    evidence: list[str] = Field(min_length=1)
    model_provider: Literal["openai", "anthropic", "gemini"]


class ClaimOutput(BaseModel):
    claim_recommended: bool
    claimed_supplier_share_pct: int | None
    evidence_cited: list[str]
    confidence: int = Field(ge=0, le=10)
    escalate_to_human: bool
    escalation_reason: str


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
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


@app.post(
    "/cases",
    status_code=status.HTTP_201_CREATED,
    response_model=CaseCreated,
)
def create_case(
    submission: CaseSubmission,
    api_key: str = Header(..., alias="X-Model-Api-Key", min_length=1),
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


@app.get("/cases/{case_id}/claim", response_model=ClaimOutput)
def get_claim(case_id: str) -> ClaimOutput:
    with CASES_LOCK:
        case = CASES.get(case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found.")
    return case.claim


@app.post(
    "/cases/{case_id}/approve",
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

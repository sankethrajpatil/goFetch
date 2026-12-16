import json
import threading
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass
from typing import Any, Literal

from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

import orchestrator_sim6_claim_calibration as calibration


MODEL_IDS = {
    "openai": "gpt-5",
    "anthropic": "claude-sonnet-4-5-20250929",
    "gemini": "gemini-3.8-flash",
}
PROVIDER_URLS = {
    "openai": "https://api.openai.com/v1/chat/completions",
    "anthropic": "https://api.anthropic.com/v1/messages",
    "gemini": (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-3.8-flash:generateContent"
    ),
}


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


def build_provider_request(
    provider: str,
    api_key: str,
    system_prompt: str,
    user_message: str,
) -> urllib.request.Request:
    model = MODEL_IDS[provider]
    if provider == "openai":
        payload = {
            "model": model,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "max_completion_tokens": 1200,
        }
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
    elif provider == "anthropic":
        payload = {
            "model": model,
            "max_tokens": 1200,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_message}],
        }
        headers = {
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
            "x-api-key": api_key,
        }
    elif provider == "gemini":
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_message}]}],
            "generationConfig": {"response_mime_type": "application/json"},
        }
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        }
    else:
        raise ValueError(f"Unsupported model provider: {provider!r}")

    url = PROVIDER_URLS[provider]
    return urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )


def extract_provider_text(provider: str, response: dict[str, Any]) -> str:
    try:
        if provider == "openai":
            text = response["choices"][0]["message"]["content"]
        elif provider == "anthropic":
            text = response["content"][0]["text"]
        elif provider == "gemini":
            text = response["candidates"][0]["content"]["parts"][0]["text"]
        else:
            raise ValueError(f"Unsupported model provider: {provider!r}")
    except (IndexError, KeyError, TypeError) as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{provider} returned an unexpected response shape.",
        ) from error
    if not isinstance(text, str):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{provider} returned non-text claim content.",
        )
    return text


def call_provider(
    provider: str,
    api_key: str,
    system_prompt: str,
    user_message: str,
) -> dict[str, Any]:
    request = build_provider_request(
        provider,
        api_key,
        system_prompt,
        user_message,
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            provider_response = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{provider} provider returned HTTP {error.code}.",
        ) from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{provider} provider request failed ({type(error).__name__}).",
        ) from error
    except json.JSONDecodeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{provider} provider returned invalid JSON.",
        ) from error

    text = extract_provider_text(provider, provider_response)
    try:
        claim = json.loads(text)
    except json.JSONDecodeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{provider} returned a claim that is not valid JSON.",
        ) from error
    if not isinstance(claim, dict):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{provider} returned a claim that is not a JSON object.",
        )
    try:
        return calibration.validate_claim(claim)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{provider} returned an invalid claim: {error}",
        ) from error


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
    claim_data = call_provider(
        submission.model_provider,
        api_key,
        calibration.SYSTEM_PROMPT,
        user_message,
    )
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

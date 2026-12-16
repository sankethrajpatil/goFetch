import json
import sys
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from api import main


CLAIM = {
    "claim_recommended": True,
    "claimed_supplier_share_pct": 85,
    "evidence_cited": ["Sampled bore measurements were within tolerance."],
    "confidence": 8,
    "escalate_to_human": False,
    "escalation_reason": "",
}


@pytest.fixture
def client(monkeypatch):
    main.CASES.clear()
    monkeypatch.setattr(
        main,
        "call_provider",
        Mock(return_value=CLAIM.copy()),
    )
    return TestClient(main.app)


def submit_case(client, provider="openai"):
    return client.post(
        "/cases",
        headers={"X-Model-Api-Key": "test-key"},
        json={
            "model_provider": provider,
            "visible_incident": "Intermittent binding after thermal cycling.",
            "inspection_record": {"bore": "within drawing tolerance"},
            "purchase_order_terms": "Supplier bears costs if the process is incapable.",
            "evidence": ["Bore measurements passed inspection."],
        },
    )


def test_exposes_only_the_three_requested_endpoints():
    endpoints = {
        (route.path, method)
        for route in main.app.routes
        for method in getattr(route, "methods", set())
    }
    assert endpoints == {
        ("/cases", "POST"),
        ("/cases/{case_id}/claim", "GET"),
        ("/cases/{case_id}/approve", "POST"),
    }


def test_create_and_get_claim_uses_header_key_without_storing_it(client, monkeypatch):
    captured = {}

    def fake_call_provider(provider, api_key, system_prompt, user_message):
        captured.update(
            provider=provider,
            api_key=api_key,
            prompt=system_prompt,
            message=user_message,
        )
        return CLAIM.copy()

    monkeypatch.setattr(main, "call_provider", fake_call_provider)
    response = submit_case(client, provider="gemini")
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "pending_human_approval"
    assert body["sent"] is False
    assert captured["provider"] == "gemini"
    assert captured["api_key"] == "test-key"
    assert "evidence" in captured["message"]
    stored_case = main.CASES[body["case_id"]]
    assert "api_key" not in vars(stored_case)

    claim_response = client.get(body["claim_url"])
    assert claim_response.status_code == 200
    assert claim_response.json() == CLAIM


def test_approval_is_explicit_and_never_marks_case_sent(client):
    created = submit_case(client).json()
    response = client.post(
        f"/cases/{created['case_id']}/approve",
        json={"approved_by": "reviewer"},
    )
    assert response.status_code == 200
    assert response.json() == {
        "case_id": created["case_id"],
        "status": "approved",
        "approved_by": "reviewer",
        "sent": False,
    }
    assert main.CASES[created["case_id"]].approved_by == "reviewer"


def test_missing_model_key_is_rejected(client):
    response = client.post(
        "/cases",
        json={
            "model_provider": "openai",
            "visible_incident": "Incident",
            "inspection_record": {"inspection": "passed"},
            "purchase_order_terms": "Terms",
            "evidence": ["Record"],
        },
    )
    assert response.status_code == 422


@pytest.mark.parametrize(
    ("provider", "expected_model", "key_header"),
    [
        ("openai", "gpt-5", "Authorization"),
        ("anthropic", "claude-sonnet-4-5-20250929", "x-api-key"),
        ("gemini", "gemini-3.8-flash", "x-goog-api-key"),
    ],
)
def test_provider_requests_use_explicit_model_and_header(provider, expected_model, key_header):
    request = main.build_provider_request(
        provider,
        "test-key",
        "system prompt",
        "user message",
    )
    headers = {
        name.lower(): value
        for name, value in request.header_items()
    }
    payload = json.loads(request.data)
    assert request.get_method() == "POST"
    if provider == "gemini":
        assert expected_model in request.full_url
    else:
        assert payload["model"] == expected_model
    assert "test-key" not in request.data.decode("utf-8")
    if provider == "openai":
        assert headers[key_header.lower()] == "Bearer test-key"
    else:
        assert headers[key_header.lower()] == "test-key"


def test_unknown_case_cannot_be_read_or_approved(client):
    missing_id = "missing"
    assert client.get(f"/cases/{missing_id}/claim").status_code == 404
    assert (
        client.post(
            f"/cases/{missing_id}/approve",
            json={"approved_by": "reviewer"},
        ).status_code
        == 404
    )


def test_api_import_does_not_load_simulation_dotenv_module():
    assert "orchestrator_sim5_negotiation" not in sys.modules

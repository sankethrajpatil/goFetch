import json
import sys
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from api import main
import llm_providers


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
        "call_llm",
        Mock(return_value=(json.dumps(CLAIM), {})),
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

    def fake_call_llm(provider, api_key, system_prompt, user_message, model=None):
        captured.update(
            provider=provider,
            api_key=api_key,
            prompt=system_prompt,
            message=user_message,
        )
        return json.dumps(CLAIM), {}

    monkeypatch.setattr(main, "call_llm", fake_call_llm)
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
def test_provider_requests_use_explicit_model_and_header(
    provider,
    expected_model,
    key_header,
    monkeypatch,
):
    if provider == "openai":
        provider_response = {
            "choices": [{"message": {"content": "{}"}}],
            "usage": {},
        }
    elif provider == "anthropic":
        provider_response = {"content": [{"text": "{}"}], "usage": {}}
    else:
        provider_response = {
            "candidates": [{"content": {"parts": [{"text": "{}"}]}}],
            "usageMetadata": {},
        }
    captured = {}

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def read(self):
            return json.dumps(provider_response).encode("utf-8")

    def fake_urlopen(request, timeout):
        captured["request"] = request
        captured["timeout"] = timeout
        return FakeResponse()

    monkeypatch.setattr(llm_providers.urllib.request, "urlopen", fake_urlopen)
    response_text, _ = llm_providers.call_llm(
        provider,
        "test-key",
        "system prompt",
        "user message",
    )
    request = captured["request"]
    headers = {
        name.lower(): value
        for name, value in request.header_items()
    }
    payload = json.loads(request.data)
    assert response_text == "{}"
    assert captured["timeout"] == 60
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

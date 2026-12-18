import importlib
import io
import json
import os
import sys
from types import SimpleNamespace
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


def test_exposes_the_three_case_endpoints():
    endpoints = {
        (route.path, method)
        for route in main.app.routes
        for method in getattr(route, "methods", set())
        if route.path.startswith("/cases")
    }
    assert endpoints == {
        ("/cases", "POST"),
        ("/cases/{case_id}/claim", "GET"),
        ("/cases/{case_id}/approve", "POST"),
    }


def test_fastapi_docs_and_openapi_schema_are_available(client):
    assert client.get("/docs").status_code == 200
    schema_response = client.get("/openapi.json")
    assert schema_response.status_code == 200
    schema = schema_response.json()
    assert schema["info"]["title"] == "goFetch Claim API"
    assert (
        schema["paths"]["/cases"]["post"]["summary"]
        == "Create a claim recommendation"
    )
    assert (
        schema["paths"]["/cases/{case_id}/approve"]["post"]["summary"]
        == "Record human approval"
    )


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
        ("openai", "gpt-5.5-pro", "Authorization"),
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
            "id": "resp_test",
            "status": "completed",
            "output": [
                {
                    "type": "message",
                    "content": [{"type": "output_text", "text": "{}"}],
                }
            ],
            "usage": {
                "input_tokens": 10,
                "output_tokens": 4,
                "output_tokens_details": {"reasoning_tokens": 1},
                "total_tokens": 14,
            },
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
    response_text, usage = llm_providers.call_llm(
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
    if provider == "openai":
        assert request.full_url == "https://api.openai.com/v1/responses"
        assert payload["model"] == expected_model
        assert payload["input"] == [
            {"role": "system", "content": "system prompt"},
            {"role": "user", "content": "user message"},
        ]
        assert payload["text"] == {"format": {"type": "json_object"}}
        assert payload["max_output_tokens"] == 8192
        assert payload["background"] is True
    elif provider == "gemini":
        assert expected_model in request.full_url
    else:
        assert payload["model"] == expected_model
    assert "test-key" not in request.data.decode("utf-8")
    if provider == "openai":
        assert headers[key_header.lower()] == "Bearer test-key"
        assert usage == {
            "prompt_tokens": 10,
            "completion_tokens": 4,
            "thoughts_tokens": 1,
            "total_tokens": 14,
        }
    else:
        assert headers[key_header.lower()] == "test-key"


def test_openai_background_response_is_polled_until_completed(monkeypatch):
    responses = [
        {"id": "resp_123", "status": "queued"},
        {
            "id": "resp_123",
            "status": "completed",
            "output": [
                {
                    "type": "message",
                    "content": [{"type": "output_text", "text": "{}"}],
                }
            ],
            "usage": {
                "input_tokens": 10,
                "output_tokens": 4,
                "total_tokens": 14,
            },
        },
    ]
    requests = []

    class FakeResponse:
        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def read(self):
            return json.dumps(self.body).encode("utf-8")

    def fake_urlopen(request, timeout):
        requests.append((request, timeout))
        return FakeResponse(responses.pop(0))

    monkeypatch.setattr(llm_providers.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(llm_providers.time, "sleep", lambda _: None)

    text, usage = llm_providers.call_llm(
        "openai",
        "test-key",
        "system prompt",
        "user message",
    )

    assert text == "{}"
    assert usage == {
        "prompt_tokens": 10,
        "completion_tokens": 4,
        "thoughts_tokens": 0,
        "total_tokens": 14,
    }
    initial_request, initial_timeout = requests[0]
    poll_request, poll_timeout = requests[1]
    assert initial_request.get_method() == "POST"
    assert json.loads(initial_request.data)["background"] is True
    assert initial_timeout == 60
    assert poll_request.get_method() == "GET"
    assert poll_request.full_url == "https://api.openai.com/v1/responses/resp_123"
    assert poll_request.get_header("Authorization") == "Bearer test-key"
    assert poll_timeout == 60


def test_openai_background_poll_retries_transient_dns_without_resubmitting(
    monkeypatch,
):
    completed_response = {
        "id": "resp_dns",
        "status": "completed",
        "output": [
            {
                "type": "message",
                "content": [{"type": "output_text", "text": "{}"}],
            }
        ],
        "usage": {},
    }
    requests = []
    sleep_delays = []

    class FakeResponse:
        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def read(self):
            return json.dumps(self.body).encode("utf-8")

    def fake_urlopen(request, timeout):
        requests.append(request)
        if request.get_method() == "POST":
            return FakeResponse({"id": "resp_dns", "status": "queued"})
        if len([item for item in requests if item.get_method() == "GET"]) == 1:
            raise llm_providers.urllib.error.URLError("temporary DNS failure")
        return FakeResponse(completed_response)

    monkeypatch.setattr(llm_providers.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(llm_providers.time, "sleep", sleep_delays.append)

    text, _ = llm_providers.call_llm(
        "openai",
        "test-key",
        "system prompt",
        "user message",
    )

    assert text == "{}"
    assert [request.get_method() for request in requests] == ["POST", "GET", "GET"]
    assert sleep_delays == [
        llm_providers.OPENAI_RESPONSE_POLL_INTERVAL_SECONDS,
        1,
    ]


def test_resume_openai_response_polls_without_submitting_new_request(monkeypatch):
    requests = []

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def read(self):
            return json.dumps(
                {
                    "id": "resp_existing",
                    "status": "completed",
                    "output": [
                        {
                            "type": "message",
                            "content": [
                                {"type": "output_text", "text": '{"ok": true}'}
                            ],
                        }
                    ],
                    "usage": {"input_tokens": 3, "output_tokens": 2},
                }
            ).encode("utf-8")

    def fake_urlopen(request, timeout):
        requests.append(request)
        return FakeResponse()

    monkeypatch.setattr(llm_providers.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(llm_providers.time, "sleep", lambda _: None)

    text, usage = llm_providers.resume_openai_response(
        "resp_existing",
        "test-key",
    )

    assert text == '{"ok": true}'
    assert usage == {
        "prompt_tokens": 3,
        "completion_tokens": 2,
        "thoughts_tokens": 0,
        "total_tokens": 5,
    }
    assert len(requests) == 1
    assert requests[0].get_method() == "GET"
    assert requests[0].full_url == (
        "https://api.openai.com/v1/responses/resp_existing"
    )


def test_openai_model_override_keeps_chat_completions_transport():
    request = llm_providers._build_provider_request(
        "openai",
        "test-key",
        "system prompt",
        "user message",
        "gpt-4o",
    )
    payload = json.loads(request.data)
    assert request.full_url == "https://api.openai.com/v1/chat/completions"
    assert payload["model"] == "gpt-4o"
    assert payload["messages"] == [
        {"role": "system", "content": "system prompt"},
        {"role": "user", "content": "user message"},
    ]


def test_provider_http_error_includes_truncated_response_body(monkeypatch):
    response_body = "provider detail: " + ("x" * 320)

    def fake_urlopen(request, timeout):
        raise llm_providers.urllib.error.HTTPError(
            request.full_url,
            404,
            "Not Found",
            {},
            io.BytesIO(response_body.encode("utf-8")),
        )

    monkeypatch.setattr(llm_providers.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(llm_providers.ProviderError) as raised:
        llm_providers.call_llm("openai", "test-key", "system", "message")

    assert str(raised.value) == (
        f"openai provider returned HTTP 404: {response_body[:300]}"
    )
    assert raised.value.status_code == 404


def test_provider_http_error_handles_non_utf8_body(monkeypatch):
    def fake_urlopen(request, timeout):
        raise llm_providers.urllib.error.HTTPError(
            request.full_url,
            400,
            "Bad Request",
            {},
            io.BytesIO(b"provider detail: \xff"),
        )

    monkeypatch.setattr(llm_providers.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(llm_providers.ProviderError) as raised:
        llm_providers.call_llm("openai", "test-key", "system", "message")

    assert str(raised.value) == "openai provider returned HTTP 400: provider detail: �"
    assert raised.value.status_code == 400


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
    assert "research.orchestrator_sim5_negotiation" not in sys.modules


def test_claim_model_provider_reads_environment_and_defaults(monkeypatch):
    calibration = main.calibration
    original_provider = os.environ.get("CLAIM_MODEL_PROVIDER")
    monkeypatch.setenv("CLAIM_MODEL_PROVIDER", "openai")
    importlib.reload(calibration)
    assert calibration.CLAIM_MODEL_PROVIDER == "openai"
    assert calibration.CLAIM_MODEL == "gpt-5.5-pro"

    if original_provider is None:
        monkeypatch.delenv("CLAIM_MODEL_PROVIDER", raising=False)
    else:
        monkeypatch.setenv("CLAIM_MODEL_PROVIDER", original_provider)
    importlib.reload(calibration)
    assert calibration.CLAIM_MODEL_PROVIDER == (
        (original_provider or "").strip() or "gemini"
    )


def configure_claim_llm(monkeypatch, provider, openai_key=None, gemini_keys=None):
    calibration = main.calibration
    calls = {}

    def fake_call_llm(
        selected_provider,
        api_key,
        system_prompt,
        user_message,
        model=None,
    ):
        calls.update(
            provider=selected_provider,
            api_key=api_key,
            model=model,
        )
        return json.dumps(CLAIM), {}

    monkeypatch.setitem(
        sys.modules,
        "research.orchestrator_sim5_negotiation",
        SimpleNamespace(
            OPENAI_API_KEY=openai_key,
            GEMINI_API_KEYS=gemini_keys or [],
        ),
    )
    monkeypatch.setattr(calibration, "CLAIM_MODEL_PROVIDER", provider)
    monkeypatch.setattr(
        calibration,
        "CLAIM_MODEL",
        llm_providers.PROVIDER_REGISTRY.get(provider, {}).get("model", ""),
    )
    monkeypatch.setattr(calibration.llm_providers, "call_llm", fake_call_llm)
    return calibration, calls


def test_claim_calibration_uses_openai_key_when_configured(monkeypatch):
    calibration, calls = configure_claim_llm(
        monkeypatch,
        "openai",
        openai_key="openai-test-key",
        gemini_keys=["gemini-test-key"],
    )
    calibration.run_claim(
        1,
        {"case_id": "A", "arm": "LLM_ONLY", "replicate": 1},
    )
    assert calls == {
        "provider": "openai",
        "api_key": "openai-test-key",
        "model": "gpt-5.5-pro",
    }


def test_claim_calibration_requires_openai_key_without_fallback(monkeypatch):
    calibration, _ = configure_claim_llm(
        monkeypatch,
        "openai",
        gemini_keys=["gemini-test-key"],
    )
    with pytest.raises(RuntimeError) as error:
        calibration.run_claim(
            1,
            {"case_id": "A", "arm": "LLM_ONLY", "replicate": 1},
        )
    assert str(error.value) == (
        "OpenAI was selected for claim calibration, but OPENAI_API_KEY "
        "(or OPEN_AI_API_KEY) is missing."
    )


def test_claim_calibration_keeps_gemini_key_rotation(monkeypatch):
    calibration, calls = configure_claim_llm(
        monkeypatch,
        "gemini",
        gemini_keys=["gemini-key-1", "gemini-key-2"],
    )
    calibration.run_claim(
        2,
        {"case_id": "A", "arm": "LLM_ONLY", "replicate": 1},
    )
    assert calls == {
        "provider": "gemini",
        "api_key": "gemini-key-2",
        "model": "gemini-3.8-flash",
    }


def test_claim_calibration_rejects_unsupported_provider(monkeypatch):
    calibration, _ = configure_claim_llm(monkeypatch, "anthropic")
    with pytest.raises(RuntimeError, match="anthropic"):
        calibration.run_claim(
            1,
            {"case_id": "A", "arm": "LLM_ONLY", "replicate": 1},
        )

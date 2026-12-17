import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


PROVIDER_REGISTRY: dict[str, dict[str, str]] = {
    "openai": {
        "model": "gpt-5.5-pro",
        "url": "https://api.openai.com/v1/chat/completions",
    },
    "anthropic": {
        "model": "claude-sonnet-4-5-20250929",
        "url": "https://api.anthropic.com/v1/messages",
    },
    "gemini": {
        "model": "gemini-3.8-flash",
        "url": (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            "{model}:generateContent"
        ),
    },
}

OPENAI_RESPONSE_POLL_INTERVAL_SECONDS = 2
OPENAI_POLL_MAX_RETRIES = 8
OPENAI_POLL_MAX_RETRY_DELAY_SECONDS = 30


class ProviderError(RuntimeError):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def _build_provider_request(
    provider: str,
    api_key: str,
    system_prompt: str,
    user_message: str,
    model: str,
) -> urllib.request.Request:
    config = PROVIDER_REGISTRY[provider]
    url = config["url"].format(model=model)
    if provider == "openai":
        if model == PROVIDER_REGISTRY["openai"]["model"]:
            url = "https://api.openai.com/v1/responses"
            payload = {
                "model": model,
                "input": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "text": {"format": {"type": "json_object"}},
                "max_output_tokens": 8192,
                "background": True,
            }
        else:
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
    else:
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_message}]}],
            "generationConfig": {"response_mime_type": "application/json"},
        }
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        }
    return urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )


def _extract_provider_response(
    provider: str,
    response: dict[str, Any],
) -> tuple[str, dict[str, int]]:
    try:
        if provider == "openai":
            raw_usage = response.get("usage", {})
            if "output" in response:
                text = "".join(
                    content["text"]
                    for item in response["output"]
                    if item.get("type") == "message"
                    for content in item.get("content", [])
                    if content.get("type") == "output_text"
                )
                prompt_tokens = raw_usage.get("input_tokens", 0)
                completion_tokens = raw_usage.get("output_tokens", 0)
                thoughts_tokens = raw_usage.get(
                    "output_tokens_details",
                    {},
                ).get("reasoning_tokens", 0)
                total_tokens = raw_usage.get(
                    "total_tokens",
                    prompt_tokens + completion_tokens,
                )
            else:
                text = response["choices"][0]["message"]["content"]
                prompt_tokens = raw_usage.get("prompt_tokens", 0)
                completion_tokens = raw_usage.get("completion_tokens", 0)
                thoughts_tokens = 0
                total_tokens = raw_usage.get(
                    "total_tokens",
                    prompt_tokens + completion_tokens,
                )
        elif provider == "anthropic":
            text = response["content"][0]["text"]
            raw_usage = response.get("usage", {})
            prompt_tokens = raw_usage.get("input_tokens", 0)
            completion_tokens = raw_usage.get("output_tokens", 0)
            thoughts_tokens = 0
            total_tokens = prompt_tokens + completion_tokens
        else:
            text = response["candidates"][0]["content"]["parts"][0]["text"]
            raw_usage = response.get("usageMetadata", {})
            prompt_tokens = raw_usage.get("promptTokenCount", 0)
            completion_tokens = raw_usage.get("candidatesTokenCount", 0)
            thoughts_tokens = raw_usage.get("thoughtsTokenCount", 0)
            total_tokens = raw_usage.get(
                "totalTokenCount",
                prompt_tokens + completion_tokens + thoughts_tokens,
            )
    except (IndexError, KeyError, TypeError) as error:
        raise ValueError(
            f"{provider} returned an unexpected response shape."
        ) from error

    if not isinstance(text, str):
        raise ValueError(f"{provider} returned non-text content.")
    return text, {
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "thoughts_tokens": thoughts_tokens,
        "total_tokens": total_tokens,
    }


def _read_provider_response(
    request: urllib.request.Request,
    provider: str,
) -> dict[str, Any]:
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            provider_response = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        try:
            response_body = error.read().decode("utf-8", errors="replace")[:300]
        except OSError:
            response_body = ""
        message = f"{provider} provider returned HTTP {error.code}"
        if response_body:
            message += f": {response_body}"
        else:
            message += "."
        raise ProviderError(
            message,
            status_code=error.code,
        ) from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise ProviderError(
            f"{provider} provider request failed ({type(error).__name__})."
        ) from error
    except json.JSONDecodeError as error:
        raise ProviderError(f"{provider} provider returned invalid JSON.") from error

    if not isinstance(provider_response, dict):
        raise ProviderError(f"{provider} provider response must be a JSON object.")
    return provider_response


def _wait_for_openai_response(
    response: dict[str, Any],
    api_key: str,
) -> dict[str, Any]:
    response_id = response.get("id")
    response_status = response.get("status")
    if not isinstance(response_id, str) or not response_id:
        raise ProviderError("OpenAI background response did not include an ID.")

    while response_status in ("queued", "in_progress"):
        time.sleep(OPENAI_RESPONSE_POLL_INTERVAL_SECONDS)
        poll_url = (
            "https://api.openai.com/v1/responses/"
            f"{urllib.parse.quote(response_id, safe='')}"
        )
        poll_request = urllib.request.Request(
            poll_url,
            headers={"Authorization": f"Bearer {api_key}"},
            method="GET",
        )
        for retry_number in range(OPENAI_POLL_MAX_RETRIES + 1):
            try:
                response = _read_provider_response(poll_request, "openai")
                break
            except ProviderError as error:
                cause = error.__cause__
                retryable = isinstance(
                    cause,
                    (urllib.error.URLError, TimeoutError),
                ) or error.status_code in (408, 429) or (
                    error.status_code is not None
                    and 500 <= error.status_code < 600
                )
                if not retryable or retry_number == OPENAI_POLL_MAX_RETRIES:
                    raise ProviderError(
                        f"Failed polling OpenAI response {response_id}: {error}",
                        status_code=error.status_code,
                    ) from error
                retry_delay = min(
                    2**retry_number,
                    OPENAI_POLL_MAX_RETRY_DELAY_SECONDS,
                )
                time.sleep(retry_delay)
        response_status = response.get("status")

    if response_status != "completed":
        details = response.get("error") or response.get("incomplete_details")
        detail_text = f": {json.dumps(details)[:300]}" if details else ""
        raise ProviderError(
            f"OpenAI response {response_id} ended with status "
            f"{response_status!r}{detail_text}"
        )
    return response


def resume_openai_response(response_id: str, api_key: str) -> tuple[str, dict]:
    if not response_id or not response_id.strip():
        raise ValueError("OpenAI response ID must not be empty.")
    if not api_key or not api_key.strip():
        raise ValueError("OpenAI API key must not be empty.")
    response = _wait_for_openai_response(
        {"id": response_id, "status": "in_progress"},
        api_key,
    )
    try:
        return _extract_provider_response("openai", response)
    except ValueError as error:
        raise ProviderError(str(error)) from error


def call_llm(
    provider: str,
    api_key: str,
    system_prompt: str,
    user_message: str,
    model: str | None = None,
) -> tuple[str, dict]:
    if provider not in PROVIDER_REGISTRY:
        raise ValueError(f"Invalid LLM provider: {provider!r}")
    if not api_key or not api_key.strip():
        raise ValueError(f"API key for provider {provider!r} must not be empty.")

    selected_model = (
        PROVIDER_REGISTRY[provider]["model"] if model is None else model
    )
    if not selected_model.strip():
        raise ValueError(f"Model for provider {provider!r} must not be empty.")
    request = _build_provider_request(
        provider,
        api_key,
        system_prompt,
        user_message,
        selected_model,
    )
    provider_response = _read_provider_response(request, provider)
    if (
        provider == "openai"
        and selected_model == PROVIDER_REGISTRY["openai"]["model"]
    ):
        provider_response = _wait_for_openai_response(provider_response, api_key)
    try:
        return _extract_provider_response(provider, provider_response)
    except ValueError as error:
        raise ProviderError(str(error)) from error

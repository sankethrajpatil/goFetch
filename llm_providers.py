import json
import urllib.error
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
            text = response["choices"][0]["message"]["content"]
            raw_usage = response.get("usage", {})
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
    try:
        return _extract_provider_response(provider, provider_response)
    except ValueError as error:
        raise ProviderError(str(error)) from error

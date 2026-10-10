"""Unit tests for model client adapters, factory, and caching mechanism."""

import pytest
import os
from src.models.base import ModelRequestPayload, ModelResponsePayload
from src.models.adapters import (
    MockModelAdapter,
    OpenAIAdapter,
    AnthropicAdapter,
    GoogleAdapter,
    OllamaAdapter,
    ModelFactory
)
from src.models.cache import DiskResponseCache, retry_with_exponential_backoff


def test_mock_model_adapter_generation():
    adapter = MockModelAdapter(model_name="mock-model")
    request = ModelRequestPayload(
        request_id="test_req_001",
        model_name="mock-model",
        provider="mock",
        user_prompt="What is the default port for SSH?",
        temperature=0.0,
        max_tokens=100
    )

    response = adapter.generate(request)

    assert isinstance(response, ModelResponsePayload)
    assert response.request_id == "test_req_001"
    assert response.provider == "mock"
    assert "22" in response.response_text
    assert response.latency >= 0.0
    assert response.token_usage["prompt_tokens"] > 0
    assert response.token_usage["completion_tokens"] > 0
    assert response.error_info is None


def test_model_factory():
    mock_adapter = ModelFactory.get_adapter(provider="mock", model_name="mock-model")
    assert isinstance(mock_adapter, MockModelAdapter)

    openai_adapter = ModelFactory.get_adapter(provider="openai", model_name="gpt-4o")
    assert isinstance(openai_adapter, OpenAIAdapter)

    anthropic_adapter = ModelFactory.get_adapter(provider="anthropic", model_name="claude-3-5-sonnet-20241022")
    assert isinstance(anthropic_adapter, AnthropicAdapter)

    google_adapter = ModelFactory.get_adapter(provider="google", model_name="gemini-1.5-pro")
    assert isinstance(google_adapter, GoogleAdapter)

    ollama_adapter = ModelFactory.get_adapter(provider="ollama", model_name="llama3:70b")
    assert isinstance(ollama_adapter, OllamaAdapter)

    with pytest.raises(ValueError):
        ModelFactory.get_adapter(provider="unknown_provider", model_name="invalid")


def test_adapters_missing_api_keys(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    req = ModelRequestPayload(
        request_id="no_key_req",
        model_name="test",
        provider="test",
        user_prompt="Hello"
    )

    openai = OpenAIAdapter()
    resp_openai = openai.generate(req)
    assert "OPENAI_API_KEY environment variable not set" in resp_openai.error_info

    anthropic = AnthropicAdapter()
    resp_anthropic = anthropic.generate(req)
    assert "ANTHROPIC_API_KEY environment variable not set" in resp_anthropic.error_info

    google = GoogleAdapter()
    resp_google = google.generate(req)
    assert "GEMINI_API_KEY environment variable not set" in resp_google.error_info


def test_disk_response_cache(tmp_path):
    cache = DiskResponseCache(cache_dir=tmp_path)
    
    req = ModelRequestPayload(
        request_id="cache_test_001",
        model_name="mock-model",
        provider="mock",
        user_prompt="What is CVE-2021-44228?"
    )

    adapter = MockModelAdapter()
    resp = adapter.generate(req)

    # Initial cache lookup returns None
    assert cache.get(req) is None

    # Store in cache
    cache.set(req, resp)

    # Subsequent cache lookup returns cached payload
    cached_resp = cache.get(req)
    assert cached_resp is not None
    assert cached_resp.cached is True
    assert cached_resp.response_text == resp.response_text

    # Clear cache
    cache.clear()
    assert cache.get(req) is None


def test_retry_with_exponential_backoff():
    attempts = 0

    def flaky_call():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            return ModelResponsePayload(
                request_id="flaky", model_name="mock", provider="mock", user_prompt="", error_info="Rate limit hit"
            )
        return ModelResponsePayload(
            request_id="flaky", model_name="mock", provider="mock", user_prompt="", response_text="Success"
        )

    resp = retry_with_exponential_backoff(flaky_call, max_retries=3, initial_delay=0.01)
    assert resp.error_info is None
    assert resp.response_text == "Success"
    assert attempts == 3

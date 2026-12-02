"""
Tests for AI provider adapter (fake, frontier, local) conforming to US-006.

Covers:
- TC-006-01: Fake complete_json for drawing_review returns fixture data
- TC-006-02: Fake with unknown feature raises AIProviderError
- TC-006-03: Env override per feature returns correct provider class
- TC-006-04: LLM_PROVIDER=bogus raises ImproperlyConfigured
- TC-006-05: Frontier with invalid then valid JSON makes 2 calls and succeeds
- TC-006-06: Frontier invalid twice raises AIProviderError after 2 calls
- TC-006-07: Frontier without key raises AIProviderError with 0 HTTP calls
- TC-006-08: Frontier request with 1 image uses vision model and sends base64
- TC-006-09: Fake embed(["a","a","b"]) returns equal vectors for 1 & 2, differing for 3
- Additional edge cases: complete_text, Anthropic style, LocalProvider, logging security
"""

import base64
import json
import logging
from pathlib import Path

import pytest
import respx
from django.core.exceptions import ImproperlyConfigured
from httpx import Response

from ai.providers import (
    AIProvider,
    AIProviderError,
    AIResult,
    FakeProvider,
    LocalProvider,
    get_provider,
)

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"


# ==============================================================================
# TC-006-01: Fake Complete JSON
# ==============================================================================


def test_tc_006_01_fake_complete_json_drawing_review(settings):
    """
    TC-006-01: Given LLM_PROVIDER=fake, when complete_json is called for drawing_review,
    it returns the fixture content as data, model == 'fake', duration_ms == 0,
    and accurate token counts with no network access.
    """
    settings.LLM_PROVIDER = "fake"
    provider = get_provider("drawing_review")
    assert isinstance(provider, FakeProvider)
    assert isinstance(provider, AIProvider)

    schema = {
        "type": "object",
        "required": ["summary", "recommendation", "findings"],
        "properties": {
            "summary": {"type": "string"},
            "recommendation": {"type": "string", "enum": ["approve", "request_changes"]},
            "findings": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["page", "issue", "x_percent", "y_percent", "confidence"],
                    "properties": {
                        "page": {"type": "integer"},
                        "issue": {"type": "string"},
                        "x_percent": {"type": "number"},
                        "y_percent": {"type": "number"},
                        "confidence": {"type": "string"},
                        "suggested_fix": {"type": "string"},
                        "analyzer": {"type": "string"},
                    },
                },
            },
        },
    }

    prompt = "Review drawing sheet 1."
    result = provider.complete_json(
        system="You are an engineering reviewer.",
        prompt=prompt,
        schema=schema,
        feature="drawing_review",
    )

    fixture_path = FIXTURES_DIR / "drawing_review.json"
    expected = json.loads(fixture_path.read_text(encoding="utf-8"))

    assert isinstance(result, AIResult)
    assert result.data == expected
    assert result.data["summary"] == "Fake summary."
    assert result.data["recommendation"] == "request_changes"
    assert len(result.data["findings"]) == 1
    assert result.data["findings"][0]["issue"] == "Fake issue"
    assert result.model == "fake"
    assert result.duration_ms == 0
    assert result.tokens_in == len(prompt) // 4
    assert result.tokens_out == len(result.text) // 4


# ==============================================================================
# TC-006-02: Fake Unknown Feature Raises AIProviderError
# ==============================================================================


def test_tc_006_02_fake_unknown_feature_raises_error(settings):
    """
    TC-006-02: Calling fake complete_json or complete_text with an unknown feature
    raises AIProviderError('No fake fixture for feature <name>').
    """
    settings.LLM_PROVIDER = "fake"
    provider = get_provider("nonexistent_feature")

    with pytest.raises(AIProviderError, match="No fake fixture for feature nonexistent_feature"):
        provider.complete_json(
            system="",
            prompt="test",
            schema={},
            feature="nonexistent_feature",
        )

    with pytest.raises(AIProviderError, match="No fake fixture for feature nonexistent_feature"):
        provider.complete_text(
            system="",
            prompt="test",
            feature="nonexistent_feature",
        )


# ==============================================================================
# TC-006-03: Environment Override per Feature
# ==============================================================================


def test_tc_006_03_env_override_per_feature(settings, monkeypatch):
    """
    TC-006-03: Given AI_FEATURE_PROFILE_DRAFT_PROVIDER=local and LLM_PROVIDER=fake,
    get_provider('profile_draft') returns LocalProvider while other features return FakeProvider.
    """
    settings.LLM_PROVIDER = "fake"
    monkeypatch.setenv("AI_FEATURE_PROFILE_DRAFT_PROVIDER", "local")
    settings.AI_FEATURE_PROFILE_DRAFT_PROVIDER = "local"

    profile_provider = get_provider("profile_draft")
    drawing_provider = get_provider("drawing_review")

    assert isinstance(profile_provider, LocalProvider)
    assert isinstance(drawing_provider, FakeProvider)


# ==============================================================================
# TC-006-04: Bogus Provider Value Raises ImproperlyConfigured
# ==============================================================================


def test_tc_006_04_bogus_provider_raises_improperly_configured(settings):
    """
    TC-006-04: An unknown provider value in LLM_PROVIDER or AI_FEATURE_<FEATURE>_PROVIDER
    raises django.core.exceptions.ImproperlyConfigured.
    """
    settings.LLM_PROVIDER = "bogus"
    with pytest.raises(ImproperlyConfigured, match="Unknown AI provider 'bogus'"):
        get_provider("drawing_review")

    settings.LLM_PROVIDER = "fake"
    settings.AI_FEATURE_DRAWING_REVIEW_PROVIDER = "invalid_provider"
    with pytest.raises(ImproperlyConfigured, match="Unknown AI provider 'invalid_provider'"):
        get_provider("drawing_review")


# ==============================================================================
# TC-006-05: Frontier Schema Retry Success (respx Mock)
# ==============================================================================


@respx.mock
def test_tc_006_05_frontier_schema_retry_success(settings):
    """
    TC-006-05: Given a frontier response returning invalid JSON on the first attempt
    and valid JSON on the second attempt, exactly 2 HTTP calls are made and valid data is returned.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-secret-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    schema = {
        "type": "object",
        "properties": {"score": {"type": "number"}},
        "required": ["score"],
    }

    route = respx.post("https://api.openai.com/v1/chat/completions")
    route.side_effect = [
        Response(
            200,
            json={
                "choices": [{"message": {"role": "assistant", "content": "not json"}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 5},
                "model": "gpt-4o",
            },
        ),
        Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": json.dumps({"score": 95.5}),
                        }
                    }
                ],
                "usage": {"prompt_tokens": 20, "completion_tokens": 10},
                "model": "gpt-4o",
            },
        ),
    ]

    provider = get_provider("drawing_review")
    result = provider.complete_json(
        system="Rate review",
        prompt="Give a score",
        schema=schema,
        feature="drawing_review",
    )

    assert route.call_count == 2
    assert result.data == {"score": 95.5}
    assert result.model == "gpt-4o"
    assert result.tokens_in == 30  # 10 + 20
    assert result.tokens_out == 15  # 5 + 10
    assert result.duration_ms >= 0


# ==============================================================================
# TC-006-06: Frontier Invalid JSON Twice Raises AIProviderError
# ==============================================================================


@respx.mock
def test_tc_006_06_frontier_invalid_twice_raises_error(settings):
    """
    TC-006-06: Frontier invalid twice raises AIProviderError after exactly 2 calls.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-secret-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    schema = {
        "type": "object",
        "properties": {"valid": {"type": "boolean"}},
        "required": ["valid"],
    }

    route = respx.post("https://api.openai.com/v1/chat/completions")
    route.side_effect = [
        Response(200, json={"choices": [{"message": {"content": "bad json 1"}}]}),
        Response(200, json={"choices": [{"message": {"content": "bad json 2"}}]}),
    ]

    provider = get_provider("drawing_review")
    with pytest.raises(AIProviderError, match="The AI response could not be read."):
        provider.complete_json(
            system="",
            prompt="Generate boolean",
            schema=schema,
            feature="drawing_review",
        )

    assert route.call_count == 2


# ==============================================================================
# TC-006-07: Frontier Without API Key Raises Without HTTP Request
# ==============================================================================


@respx.mock
def test_tc_006_07_frontier_without_key_raises_error_no_http(settings):
    """
    TC-006-07: Frontier without API key raises AIProviderError with 0 calls.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = ""

    route = respx.post("https://api.openai.com/v1/chat/completions").respond(200)

    provider = get_provider("drawing_review")
    with pytest.raises(AIProviderError, match="AI provider is not configured."):
        provider.complete_text(
            system="",
            prompt="Hello",
            feature="drawing_review",
        )

    assert route.call_count == 0


# ==============================================================================
# TC-006-08: Frontier Request with Image Uses Vision Model and Base64 Payload
# ==============================================================================


@respx.mock
def test_tc_006_08_frontier_with_image_uses_vision_model(settings):
    """
    TC-006-08: Frontier request with image uses vision model and contains base64 image data.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-secret-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o-mini"
    settings.LLM_FRONTIER_VISION_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    fake_png = b"\x89PNG\r\n\x1a\nfakeimagebytes"
    expected_b64 = base64.b64encode(fake_png).decode("utf-8")

    route = respx.post("https://api.openai.com/v1/chat/completions").respond(
        200,
        json={
            "choices": [{"message": {"content": "Inspected drawing."}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 20},
            "model": "gpt-4o",
        },
    )

    provider = get_provider("drawing_review")
    result = provider.complete_text(
        system="Vision inspection",
        prompt="Inspect this section",
        images=[fake_png],
        feature="drawing_review",
    )

    assert route.call_count == 1
    sent_request = json.loads(route.calls.last.request.content.decode("utf-8"))
    assert sent_request["model"] == "gpt-4o"
    user_content = sent_request["messages"][1]["content"]
    assert any(
        isinstance(item, dict)
        and item.get("type") == "image_url"
        and expected_b64 in item.get("image_url", {}).get("url", "")
        for item in user_content
    )
    assert result.text == "Inspected drawing."
    assert result.model == "gpt-4o"


# ==============================================================================
# TC-006-09: Fake Provider Embed Vectors
# ==============================================================================


def test_tc_006_09_fake_embed_determinism():
    """
    TC-006-09: Fake embed(["a","a","b"]) returns equal vectors for 1 and 2,
    differing for 3, length 8.
    """
    provider = FakeProvider()
    vectors = provider.embed(texts=["a", "a", "b"], feature="reference_embed")

    assert len(vectors) == 3
    assert len(vectors[0]) == 8
    assert len(vectors[1]) == 8
    assert len(vectors[2]) == 8
    assert vectors[0] == vectors[1]
    assert vectors[0] != vectors[2]
    assert all(isinstance(val, float) for val in vectors[0])


# ==============================================================================
# Additional Edge Cases & Integration Tests
# ==============================================================================


def test_fake_complete_text_all_fixtures(settings):
    """
    Verify complete_text behavior for all built-in fixtures:
    assistant_reply returns 'Fake assistant reply.', profile_draft returns 'Fake profile draft.',
    data is None, duration_ms == 0, model == 'fake'.
    """
    settings.LLM_PROVIDER = "fake"

    reply_result = get_provider("assistant_reply").complete_text(
        system="sys", prompt="What is GD&T?", feature="assistant_reply"
    )
    assert reply_result.text == "Fake assistant reply."
    assert reply_result.data is None
    assert reply_result.model == "fake"
    assert reply_result.duration_ms == 0

    draft_result = get_provider("profile_draft").complete_text(
        system="sys", prompt="Draft DFM profile", feature="profile_draft"
    )
    assert draft_result.text == "Fake profile draft."
    assert draft_result.data is None
    assert draft_result.model == "fake"
    assert draft_result.duration_ms == 0

    review_result = get_provider("drawing_review").complete_text(
        system="sys", prompt="Summarize", feature="drawing_review"
    )
    assert "Fake summary." in review_result.text
    assert review_result.data is None
    assert review_result.model == "fake"


@respx.mock
def test_frontier_anthropic_api_style_mocking(settings):
    """
    Verify frontier provider supports LLM_FRONTIER_API_STYLE='anthropic' with x-api-key,
    anthropic-version headers, and content text block parsing.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.anthropic.com/v1"
    settings.LLM_FRONTIER_API_KEY = "ant-test-key"
    settings.LLM_FRONTIER_MODEL = "claude-3-5-sonnet-20241022"
    settings.LLM_FRONTIER_API_STYLE = "anthropic"

    valid_data = {"summary": "Anthropic response valid", "findings": []}

    route = respx.post("https://api.anthropic.com/v1/messages").respond(
        200,
        json={
            "id": "msg_01X",
            "type": "message",
            "role": "assistant",
            "content": [{"type": "text", "text": json.dumps(valid_data)}],
            "model": "claude-3-5-sonnet-20241022",
            "usage": {"input_tokens": 42, "output_tokens": 18},
        },
    )

    provider = get_provider("drawing_review")
    result = provider.complete_json(
        system="Anthropic system",
        prompt="Anthropic user prompt",
        schema={"type": "object", "required": ["summary"]},
        feature="drawing_review",
    )

    assert route.call_count == 1
    req = route.calls[0].request
    assert req.headers.get("x-api-key") == "ant-test-key"
    assert req.headers.get("anthropic-version") == "2023-06-01"
    assert result.data == valid_data
    assert result.tokens_in == 42
    assert result.tokens_out == 18
    assert result.model == "claude-3-5-sonnet-20241022"


@respx.mock
def test_local_provider_openai_compatible_endpoint(settings):
    """
    Verify LocalProvider connects to LLM_LOCAL_BASE_URL using LLM_LOCAL_MODEL
    without requiring frontier API credentials.
    """
    settings.LLM_LOCAL_BASE_URL = "http://localhost:11434/v1"
    settings.LLM_LOCAL_MODEL = "llama3"

    route = respx.post("http://localhost:11434/v1/chat/completions").respond(
        200,
        json={
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": '{"summary": "Local Ollama output", "findings": []}',
                    }
                }
            ],
            "usage": {"prompt_tokens": 50, "completion_tokens": 20},
            "model": "llama3",
        },
    )

    provider = LocalProvider()
    result = provider.complete_json(
        system="Local sys",
        prompt="Local prompt",
        schema={"type": "object"},
        feature="drawing_review",
    )

    assert route.call_count == 1
    assert result.data == {"summary": "Local Ollama output", "findings": []}
    assert result.model == "llama3"


@respx.mock
def test_frontier_prompt_logging_never_leaks_api_key_or_raw_images(settings, caplog):
    """
    When AI_LOG_PROMPTS is true, prompt and response are logged at DEBUG,
    but API keys and raw binary image bytes are strictly omitted from log records.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    secret_key = "super-secret-frontier-key-never-log"
    settings.LLM_FRONTIER_API_KEY = secret_key
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"
    settings.AI_LOG_PROMPTS = True

    fake_png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDRsensitivedata"

    respx.post("https://api.openai.com/v1/chat/completions").respond(
        200,
        json={
            "choices": [{"message": {"role": "assistant", "content": "Logged response."}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5},
            "model": "gpt-4o",
        },
    )

    with caplog.at_level(logging.DEBUG):
        provider = get_provider("assistant_reply")
        provider.complete_text(
            system="Prompt logging test",
            prompt="Hello AI",
            images=[fake_png],
            feature="assistant_reply",
        )

    log_output = caplog.text
    assert secret_key not in log_output
    assert str(fake_png) not in log_output

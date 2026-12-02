"""
Adversarial stress harness for AI Provider Adapter (US-006).

Stress tests:
1. get_provider routing, precedence, case-insensitivity, whitespace, invalid names.
2. Secret leak prevention & prompt logging (API keys, raw images vs metadata).
3. Exception safety across HTTP error codes (401, 403, 404, 429, 500, 502, 503, 504),
   timeouts (ConnectTimeout, ReadTimeout), connection failures, and sanitization.
"""

import json
import logging

import httpx
import pytest
import respx
from django.core.exceptions import ImproperlyConfigured
from django.test import override_settings
from httpx import Response

from ai.providers import (
    AIProvider,
    AIProviderError,
    FakeProvider,
    FrontierProvider,
    LocalProvider,
    get_provider,
)

# ==============================================================================
# Challenge 1: get_provider Routing & Precedence Stress Tests
# ==============================================================================


def test_get_provider_default_routing_all_features(settings):
    """
    When LLM_PROVIDER="fake", get_provider returns FakeProvider for all recognized features.
    """
    settings.LLM_PROVIDER = "fake"
    for feature in [
        "drawing_review",
        "model_review",
        "assistant_reply",
        "profile_draft",
        "reference_embed",
    ]:
        provider = get_provider(feature)
        assert isinstance(provider, FakeProvider)
        assert isinstance(provider, AIProvider)


def test_get_provider_global_frontier_routing_all_features():
    """
    When LLM_PROVIDER="frontier" with no per-feature overrides, get_provider returns
    FrontierProvider for all recognized features.
    """
    with override_settings(
        LLM_PROVIDER="frontier",
        AI_FEATURE_DRAWING_REVIEW_PROVIDER=None,
        AI_FEATURE_MODEL_REVIEW_PROVIDER=None,
        AI_FEATURE_ASSISTANT_REPLY_PROVIDER=None,
        AI_FEATURE_PROFILE_DRAFT_PROVIDER=None,
        AI_FEATURE_REFERENCE_EMBED_PROVIDER=None,
    ):
        for feature in [
            "drawing_review",
            "model_review",
            "assistant_reply",
            "profile_draft",
            "reference_embed",
        ]:
            provider = get_provider(feature)
            assert isinstance(provider, FrontierProvider)
            assert isinstance(provider, AIProvider)


def test_get_provider_global_local_routing_all_features():
    """
    When LLM_PROVIDER="local" with no per-feature overrides, get_provider returns
    LocalProvider for all recognized features.
    """
    with override_settings(
        LLM_PROVIDER="local",
        AI_FEATURE_DRAWING_REVIEW_PROVIDER=None,
        AI_FEATURE_MODEL_REVIEW_PROVIDER=None,
        AI_FEATURE_ASSISTANT_REPLY_PROVIDER=None,
        AI_FEATURE_PROFILE_DRAFT_PROVIDER=None,
        AI_FEATURE_REFERENCE_EMBED_PROVIDER=None,
    ):
        for feature in [
            "drawing_review",
            "model_review",
            "assistant_reply",
            "profile_draft",
            "reference_embed",
        ]:
            provider = get_provider(feature)
            assert isinstance(provider, LocalProvider)
            assert isinstance(provider, AIProvider)


def test_get_provider_feature_override_precedence(settings):
    """
    Per-feature overrides take strict precedence over global LLM_PROVIDER.
    """
    settings.LLM_PROVIDER = "fake"
    settings.AI_FEATURE_DRAWING_REVIEW_PROVIDER = "frontier"
    settings.AI_FEATURE_PROFILE_DRAFT_PROVIDER = "local"

    # Overridden features
    assert isinstance(get_provider("drawing_review"), FrontierProvider)
    assert isinstance(get_provider("profile_draft"), LocalProvider)

    # Non-overridden features fall back to global fake
    assert isinstance(get_provider("assistant_reply"), FakeProvider)
    assert isinstance(get_provider("model_review"), FakeProvider)
    assert isinstance(get_provider("reference_embed"), FakeProvider)


def test_get_provider_case_insensitivity_and_whitespace(settings):
    """
    Feature names and provider names must be case-insensitive and tolerant of whitespace.
    """
    settings.LLM_PROVIDER = "  FAKE  "
    settings.AI_FEATURE_DRAWING_REVIEW_PROVIDER = "  Frontier "

    # Case variations of feature name
    assert isinstance(get_provider("drawing_review"), FrontierProvider)
    assert isinstance(get_provider("DRAWING_REVIEW"), FrontierProvider)
    assert isinstance(get_provider("Drawing_Review"), FrontierProvider)
    assert isinstance(get_provider("dRaWiNg_ReViEw"), FrontierProvider)

    # Fallback feature with mixed case
    assert isinstance(get_provider("ASSISTANT_REPLY"), FakeProvider)
    assert isinstance(get_provider("assistant_Reply"), FakeProvider)


@pytest.mark.parametrize(
    "invalid_provider",
    [
        "nonexistent_vendor",
        "bogus",
        "chatgpt",
        "claude",
        "ollama",
        "",
        "   ",
    ],
)
def test_get_provider_invalid_global_provider_raises_improperly_configured(
    settings, invalid_provider
):
    """
    Any unrecognized provider string in LLM_PROVIDER must raise ImproperlyConfigured.
    """
    settings.LLM_PROVIDER = invalid_provider
    with pytest.raises(ImproperlyConfigured, match="Unknown AI provider"):
        get_provider("drawing_review")


@pytest.mark.parametrize(
    "invalid_provider",
    [
        "nonexistent_vendor",
        "unknown_model_family",
        "bad_override",
    ],
)
def test_get_provider_invalid_feature_override_raises_improperly_configured(
    settings, invalid_provider
):
    """
    An invalid per-feature override must raise ImproperlyConfigured even if LLM_PROVIDER is valid.
    """
    settings.LLM_PROVIDER = "fake"
    settings.AI_FEATURE_DRAWING_REVIEW_PROVIDER = invalid_provider
    with pytest.raises(ImproperlyConfigured, match="Unknown AI provider"):
        get_provider("drawing_review")


def test_get_provider_settings_override_precedence():
    """
    When per-feature and global settings are configured via override_settings,
    per-feature overrides win and un-overridden features fall back to global LLM_PROVIDER.
    """
    with override_settings(
        AI_FEATURE_DRAWING_REVIEW_PROVIDER="frontier",
        AI_FEATURE_ASSISTANT_REPLY_PROVIDER=None,
        LLM_PROVIDER="local",
    ):
        assert isinstance(get_provider("drawing_review"), FrontierProvider)
        assert isinstance(get_provider("assistant_reply"), LocalProvider)


# ==============================================================================
# Challenge 2: Secret Leak Prevention & Prompt Logging Sanitization
# ==============================================================================


@respx.mock
def test_prompt_logging_enabled_never_leaks_api_key(settings, caplog):
    """
    When AI_LOG_PROMPTS=True, verify that sensitive API keys are never recorded
    in any log record across complete_text, complete_json, and embed.
    """
    secret_key = "sk-test-secret-12345-do-not-leak"
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = secret_key
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"
    settings.AI_LOG_PROMPTS = True

    # 1. complete_text
    chat_route = respx.post("https://api.openai.com/v1/chat/completions").respond(
        200,
        json={
            "choices": [{"message": {"role": "assistant", "content": "Text reply"}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5},
            "model": "gpt-4o",
        },
    )

    with caplog.at_level(logging.DEBUG):
        provider = get_provider("assistant_reply")
        res_text = provider.complete_text(
            system="System guidance",
            prompt="User question",
            feature="assistant_reply",
        )

    assert res_text.text == "Text reply"
    assert secret_key not in caplog.text

    # 2. complete_json
    schema = {"type": "object", "properties": {"status": {"type": "string"}}}
    chat_route.side_effect = [
        Response(
            200,
            json={
                "choices": [{"message": {"role": "assistant", "content": '{"status": "ok"}'}}],
                "usage": {"prompt_tokens": 12, "completion_tokens": 4},
                "model": "gpt-4o",
            },
        )
    ]

    with caplog.at_level(logging.DEBUG):
        res_json = provider.complete_json(
            system="System guidance",
            prompt="User question json",
            schema=schema,
            feature="assistant_reply",
        )

    assert res_json.data == {"status": "ok"}
    assert secret_key not in caplog.text

    # 3. embed
    respx.post("https://api.openai.com/v1/embeddings").respond(
        200,
        json={
            "data": [{"embedding": [0.1, 0.2, 0.3], "index": 0}],
        },
    )

    with caplog.at_level(logging.DEBUG):
        vectors = provider.embed(
            texts=["embed text 1"],
            feature="reference_embed",
        )

    assert len(vectors) == 1
    assert secret_key not in caplog.text


@respx.mock
def test_prompt_logging_never_dumps_raw_images(settings, caplog):
    """
    When AI_LOG_PROMPTS=True, raw image byte payloads and large base64 strings
    must never be dumped to the log; only metadata (e.g. image count) is recorded.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_VISION_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"
    settings.AI_LOG_PROMPTS = True

    # 50 KB raw image payload
    large_payload = b"\x89PNG\r\n\x1a\n" + (b"SENSITIVE_BINARY_PIXEL_DATA" * 2000)

    respx.post("https://api.openai.com/v1/chat/completions").respond(
        200,
        json={
            "choices": [{"message": {"role": "assistant", "content": "Image processed"}}],
            "usage": {"prompt_tokens": 500, "completion_tokens": 10},
            "model": "gpt-4o",
        },
    )

    with caplog.at_level(logging.DEBUG):
        provider = get_provider("drawing_review")
        provider.complete_text(
            system="Engineering review",
            prompt="Analyze this technical sheet",
            images=[large_payload],
            feature="drawing_review",
        )

    log_output = caplog.text
    # Raw byte representation and large token repetition must not appear
    assert str(large_payload) not in log_output
    assert "SENSITIVE_BINARY_PIXEL_DATA" not in log_output
    # Only metadata summary
    assert "1 image(s)" in log_output


@respx.mock
def test_prompt_logging_disabled_omits_prompt_and_system(settings, caplog):
    """
    When AI_LOG_PROMPTS=False (default), prompt and system instructions
    must NOT be emitted in DEBUG or INFO logs.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"
    settings.AI_LOG_PROMPTS = False

    secret_prompt = "TOP_SECRET_PROPRIETARY_BLUEPRINT_9999"
    secret_system = "CONFIDENTIAL_SYSTEM_PROMPT_8888"

    respx.post("https://api.openai.com/v1/chat/completions").respond(
        200,
        json={
            "choices": [{"message": {"role": "assistant", "content": "Safe response"}}],
            "usage": {"prompt_tokens": 20, "completion_tokens": 5},
            "model": "gpt-4o",
        },
    )

    with caplog.at_level(logging.DEBUG):
        provider = get_provider("drawing_review")
        provider.complete_text(
            system=secret_system,
            prompt=secret_prompt,
            feature="drawing_review",
        )

    log_output = caplog.text
    assert secret_prompt not in log_output
    assert secret_system not in log_output


@respx.mock
def test_anthropic_logging_sanitization(settings, caplog):
    """
    Anthropic API style respects AI_LOG_PROMPTS, omits API key and raw image bytes.
    """
    secret_key = "sk-ant-test-super-secret-key-987"
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.anthropic.com/v1"
    settings.LLM_FRONTIER_API_KEY = secret_key
    settings.LLM_FRONTIER_MODEL = "claude-3-5-sonnet-20241022"
    settings.LLM_FRONTIER_API_STYLE = "anthropic"
    settings.AI_LOG_PROMPTS = True

    raw_image = b"\x89PNG\r\n\x1a\n" + (b"CONFIDENTIAL_ANTHROPIC_IMAGE" * 100)

    respx.post("https://api.anthropic.com/v1/messages").respond(
        200,
        json={
            "content": [{"type": "text", "text": "Anthropic processed."}],
            "usage": {"input_tokens": 50, "output_tokens": 10},
            "model": "claude-3-5-sonnet-20241022",
        },
    )

    with caplog.at_level(logging.DEBUG):
        provider = get_provider("drawing_review")
        provider.complete_text(
            system="Anthropic sys",
            prompt="Anthropic prompt",
            images=[raw_image],
            feature="drawing_review",
        )

    log_output = caplog.text
    assert secret_key not in log_output
    assert "CONFIDENTIAL_ANTHROPIC_IMAGE" not in log_output
    assert "1 image(s)" in log_output


# ==============================================================================
# Challenge 3: Exception Safety & Upstream Error Sanitization
# ==============================================================================


@pytest.mark.parametrize(
    "status_code",
    [401, 403, 404, 429, 500, 502, 503, 504],
)
@respx.mock
def test_http_status_errors_raise_clean_user_safe_exception(settings, status_code):
    """
    All HTTP error statuses from OpenAI endpoint raise AIProviderError with safe message
    and zero leakage of headers, tokens, or upstream bodies.
    """
    settings.LLM_PROVIDER = "frontier"
    secret_key = "sk-super-secret-key-must-not-leak"
    target_url = "https://api.openai.com/v1/chat/completions"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = secret_key
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    # Mock response returning sensitive upstream message containing key and query tokens
    respx.post(target_url).respond(
        status_code,
        json={
            "error": {
                "message": (
                    f"Authorization failed with Bearer {secret_key} "
                    "on query token TOP_SECRET_QUERY_TOKEN"
                ),
                "type": "invalid_request_error",
                "internal_trace": "/srv/vendor/auth/token_verifier.py line 402",
            }
        },
    )

    provider = get_provider("drawing_review")
    with pytest.raises(AIProviderError) as exc_info:
        provider.complete_text(
            system="",
            prompt="Hello",
            feature="drawing_review",
        )

    exc_msg = str(exc_info.value)

    # 1. Message must be user-safe
    assert exc_msg == f"AI provider request failed with status {status_code}."

    # 2. Must not leak credentials, query strings, headers, or internal vendor traces
    assert secret_key not in exc_msg
    assert "TOP_SECRET_QUERY_TOKEN" not in exc_msg
    assert "token_verifier.py" not in exc_msg
    assert "Bearer" not in exc_msg


@pytest.mark.parametrize(
    "status_code",
    [401, 429, 500, 503],
)
@respx.mock
def test_anthropic_http_status_errors_raise_clean_user_safe_exception(settings, status_code):
    """
    Anthropic API HTTP error statuses raise AIProviderError without leaking credentials.
    """
    settings.LLM_PROVIDER = "frontier"
    secret_key = "sk-ant-secret-key-must-not-leak"
    settings.LLM_FRONTIER_BASE_URL = "https://api.anthropic.com/v1"
    settings.LLM_FRONTIER_API_KEY = secret_key
    settings.LLM_FRONTIER_MODEL = "claude-3-5-sonnet-20241022"
    settings.LLM_FRONTIER_API_STYLE = "anthropic"

    respx.post("https://api.anthropic.com/v1/messages").respond(
        status_code,
        json={"type": "error", "error": {"message": f"Invalid key: {secret_key}"}},
    )

    provider = get_provider("drawing_review")
    with pytest.raises(AIProviderError) as exc_info:
        provider.complete_text(
            system="",
            prompt="Hello",
            feature="drawing_review",
        )

    exc_msg = str(exc_info.value)
    assert exc_msg == f"AI provider request failed with status {status_code}."
    assert secret_key not in exc_msg


@pytest.mark.parametrize(
    "exception_to_raise,expected_message",
    [
        (
            httpx.ConnectTimeout("Connection timed out to https://api.openai.com/v1"),
            "The AI service request timed out.",
        ),
        (
            httpx.ReadTimeout("Read timed out after 180.0 seconds"),
            "The AI service request timed out.",
        ),
        (
            httpx.ConnectError(
                "[Errno 111] Connection refused by 192.168.1.100:443 with token=SECRET"
            ),
            "The AI service is temporarily unavailable.",
        ),
    ],
)
@respx.mock
def test_network_timeouts_and_connection_errors_are_sanitized(
    settings, exception_to_raise, expected_message
):
    """
    Low-level network errors and timeouts are translated to clean user-safe AIProviderError
    messages without internal IP addresses, sockets, or tokens.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    respx.post("https://api.openai.com/v1/chat/completions").mock(side_effect=exception_to_raise)

    provider = get_provider("drawing_review")
    with pytest.raises(AIProviderError) as exc_info:
        provider.complete_text(system="", prompt="test", feature="drawing_review")

    exc_msg = str(exc_info.value)
    assert exc_msg == expected_message
    assert "SECRET" not in exc_msg
    assert "192.168.1.100" not in exc_msg


@respx.mock
def test_embeddings_exception_safety(settings):
    """
    OpenAI embeddings endpoint errors are sanitized to AIProviderError.
    """
    settings.LLM_PROVIDER = "frontier"
    secret_key = "sk-embed-secret-key-never-leak"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = secret_key
    settings.LLM_FRONTIER_EMBED_MODEL = "text-embedding-3-small"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    # Status error
    respx.post("https://api.openai.com/v1/embeddings").respond(
        429,
        json={"error": {"message": f"Rate limit for key {secret_key}"}},
    )

    provider = get_provider("reference_embed")
    with pytest.raises(AIProviderError) as exc_info:
        provider.embed(texts=["test embedding"], feature="reference_embed")

    exc_msg = str(exc_info.value)
    assert exc_msg == "AI provider request failed with status 429."
    assert secret_key not in exc_msg


@respx.mock
def test_malformed_empty_choices_handled_safely(settings):
    """
    When upstream returns 200 OK but with an empty 'choices' list or malformed body,
    AIProviderError('The AI response could not be read.') is raised without crashing.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    respx.post("https://api.openai.com/v1/chat/completions").respond(
        200,
        json={"choices": []},
    )

    provider = get_provider("drawing_review")
    with pytest.raises(AIProviderError, match="The AI response could not be read."):
        provider.complete_text(system="", prompt="test", feature="drawing_review")


@respx.mock
def test_complete_json_retry_http_failure_handling(settings):
    """
    In complete_json, if the first attempt returns invalid JSON and the retry attempt
    encounters an HTTP 500, it raises AIProviderError with the HTTP 500 status message.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    schema = {"type": "object", "properties": {"score": {"type": "number"}}}

    route = respx.post("https://api.openai.com/v1/chat/completions")
    route.side_effect = [
        # Call 1: invalid json
        Response(
            200,
            json={"choices": [{"message": {"content": "not json"}}]},
        ),
        # Call 2: server error
        Response(500, json={"error": "internal outage"}),
    ]

    provider = get_provider("drawing_review")
    with pytest.raises(AIProviderError, match="AI provider request failed with status 500."):
        provider.complete_json(
            system="",
            prompt="give score",
            schema=schema,
            feature="drawing_review",
        )

    assert route.call_count == 2


@respx.mock
def test_local_provider_connection_failure_handling(settings):
    """
    LocalProvider (Ollama) raises clean AIProviderError when Ollama daemon is unreachable.
    """
    settings.LLM_LOCAL_BASE_URL = "http://localhost:11434/v1"
    settings.LLM_LOCAL_MODEL = "llama3.1:8b"

    respx.post("http://localhost:11434/v1/chat/completions").mock(
        side_effect=httpx.ConnectError("Connection refused to 127.0.0.1:11434")
    )

    provider = LocalProvider()
    with pytest.raises(
        AIProviderError, match="The AI service is temporarily unavailable."
    ) as exc_info:
        provider.complete_text(system="", prompt="hello", feature="drawing_review")

    assert "127.0.0.1" not in str(exc_info.value)


# ==============================================================================
# Additional Adversarial Stress Tests
# ==============================================================================


@pytest.mark.parametrize("non_string_val", [12345, False, True, 45.67, ("fake",)])
def test_get_provider_hashable_non_string_settings_raise_improperly_configured(
    settings, non_string_val
):
    """
    Hashable non-string values configured in LLM_PROVIDER raise ImproperlyConfigured.
    """
    settings.LLM_PROVIDER = non_string_val
    with pytest.raises(ImproperlyConfigured, match="Unknown AI provider"):
        get_provider("drawing_review")


@pytest.mark.parametrize("unhashable_val", [["fake"], {"provider": "fake"}])
def test_get_provider_unhashable_settings_raise_typeerror(settings, unhashable_val):
    """
    Unhashable container types configured in LLM_PROVIDER raise TypeError
    because KNOWN_PROVIDERS is queried with an unhashable key before type validation.
    """
    settings.LLM_PROVIDER = unhashable_val
    with pytest.raises(TypeError, match="unhashable type"):
        get_provider("drawing_review")


@respx.mock
def test_conversational_preamble_triggers_schema_retry(settings):
    """
    When the model returns conversational text preceding a markdown fence on attempt 1,
    it triggers JSONDecodeError, prompts for correction, and succeeds if attempt 2
    is valid JSON.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    schema = {"type": "object", "properties": {"verdict": {"type": "string"}}}

    route = respx.post("https://api.openai.com/v1/chat/completions")
    route.side_effect = [
        Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": 'Here is the result:\n```json\n{"verdict": "pass"}\n```'
                        }
                    }
                ],
                "usage": {"prompt_tokens": 10, "completion_tokens": 10},
            },
        ),
        Response(
            200,
            json={
                "choices": [{"message": {"content": '{"verdict": "pass"}'}}],
                "usage": {"prompt_tokens": 20, "completion_tokens": 5},
            },
        ),
    ]

    provider = get_provider("drawing_review")
    result = provider.complete_json(
        system="", prompt="Test prompt", schema=schema, feature="drawing_review"
    )

    assert route.call_count == 2
    assert result.data == {"verdict": "pass"}
    assert result.tokens_in == 30
    assert result.tokens_out == 15


@respx.mock
def test_prompt_logging_multi_image_metadata(settings, caplog):
    """
    When multiple images are provided, prompt logging accurately records the count
    and never leaks binary fragments.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_VISION_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"
    settings.AI_LOG_PROMPTS = True

    images = [
        b"\x89PNG\r\n\x1a\nimg1data",
        b"\x89PNG\r\n\x1a\nimg2data",
        b"\x89PNG\r\n\x1a\nimg3data",
    ]

    respx.post("https://api.openai.com/v1/chat/completions").respond(
        200,
        json={
            "choices": [{"message": {"content": "Multi-image processed"}}],
            "usage": {"prompt_tokens": 60, "completion_tokens": 10},
        },
    )

    with caplog.at_level(logging.DEBUG):
        provider = get_provider("drawing_review")
        provider.complete_text(
            system="Vision check",
            prompt="Inspect all 3 views",
            images=images,
            feature="drawing_review",
        )

    log_output = caplog.text
    assert "3 image(s)" in log_output
    assert "img1data" not in log_output
    assert "img2data" not in log_output
    assert "img3data" not in log_output


@respx.mock
def test_unicode_and_emojis_handled_safely(settings):
    """
    Complex Unicode characters, engineering symbols (📐, 🔧), and emojis in prompts
    do not cause encoding errors or token truncation issues.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    unicode_prompt = "Review drawing 📐 with tolerance ±0.05mm and surface finish Ra 0.8µm ⚠️🔧"

    route = respx.post("https://api.openai.com/v1/chat/completions").respond(
        200,
        json={
            "choices": [{"message": {"content": "Unicode prompt processed."}}],
            "usage": {"prompt_tokens": 25, "completion_tokens": 8},
        },
    )

    provider = get_provider("drawing_review")
    result = provider.complete_text(
        system="Engineering system",
        prompt=unicode_prompt,
        feature="drawing_review",
    )

    assert result.text == "Unicode prompt processed."
    sent_request = json.loads(route.calls.last.request.content.decode("utf-8"))
    assert unicode_prompt in sent_request["messages"][1]["content"]


@respx.mock
def test_usage_block_missing_tokens_defaults_safely(settings):
    """
    If the upstream AI provider returns an empty usage dict or missing prompt/completion
    token keys, tokens_in and tokens_out safely default to 0 without throwing KeyError.
    """
    settings.LLM_PROVIDER = "frontier"
    settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
    settings.LLM_FRONTIER_API_KEY = "test-key"
    settings.LLM_FRONTIER_MODEL = "gpt-4o"
    settings.LLM_FRONTIER_API_STYLE = "openai"

    respx.post("https://api.openai.com/v1/chat/completions").respond(
        200,
        json={
            "choices": [{"message": {"content": "Processed without usage"}}],
            "usage": {},
        },
    )

    provider = get_provider("assistant_reply")
    result = provider.complete_text(
        system="",
        prompt="Explain tolerance stackup",
        feature="assistant_reply",
    )

    assert result.tokens_in == 0
    assert result.tokens_out == 0
    assert result.text == "Processed without usage"

"""
Adversarial stress tests for AI Provider Adapter (Milestone 4 / US-006).

Stress tests:
1. Embedding Determinism, Invariance, and Collision Resistance.
2. FrontierProvider Pre-Request Key Guard.
3. Image & Vision Model Switching.
4. Schema Retry Adversarial Scenarios.
5. Network Failure & Timeout Resilience.
"""

import base64
import json

import httpx
import pytest
import respx
from httpx import Response

from ai.providers import AIProviderError, FakeProvider, FrontierProvider
from ai.providers.http_client import clean_and_parse_json

# ==============================================================================
# Challenge 1: Embedding Determinism, Invariance & Edge Cases
# ==============================================================================


class TestEmbeddingDeterminismAndInvariance:
    """Adversarial stress-testing of FakeProvider.embed()."""

    def test_identical_strings_yield_bit_identical_vectors(self):
        provider = FakeProvider()
        test_strings = [
            "engineering tolerance",
            "   leading and trailing spaces   ",
            "Special characters: !@#$%^&*()_+{}[]:;\"'<>?,./~`",
            "Multi-line\nwith\r\nvarious\twhitespace",
            "Unicode: 📐 ⚡ 机械加工 100±0.05mm",
        ]
        for s in test_strings:
            v1 = provider.embed(texts=[s], feature="reference_embed")[0]
            v2 = provider.embed(texts=[s], feature="reference_embed")[0]
            assert v1 == v2
            assert len(v1) == 8
            assert all(isinstance(x, float) for x in v1)

    def test_differing_strings_yield_distinct_vectors(self):
        provider = FakeProvider()
        candidates = [
            "tolerancing standard ISO 2768-m",
            "tolerancing standard ISO 2768-c",
            "tolerancing standard ISO 2768-f",
            "a",
            "b",
            "aa",
            "ab",
            "ba",
            "bb",
            "1",
            "0",
        ]
        vectors = provider.embed(texts=candidates, feature="reference_embed")
        assert len(vectors) == len(candidates)
        for i in range(len(vectors)):
            for j in range(i + 1, len(vectors)):
                assert vectors[i] != vectors[j], (
                    f"Collision between {candidates[i]!r} and {candidates[j]!r}"
                )

    def test_extreme_inputs_empty_long_unicode_emoji_newlines(self):
        provider = FakeProvider()
        empty_str = ""
        ten_k_str = "A" * 10_000
        complex_unicode = "こんにちは世界 / Здравствуй, мир / مرحبا بالعالم"
        emoji_family = "👨‍👩‍👧‍👦 🔬 🔩 📐 🧪 🤖 🚀"
        newlines_only = "\n\n\r\n\t\r\n"
        zero_width = "\u200b\u200c\u200d\ufeff"

        inputs = [
            empty_str,
            ten_k_str,
            complex_unicode,
            emoji_family,
            newlines_only,
            zero_width,
        ]
        vectors = provider.embed(texts=inputs, feature="reference_embed")

        assert len(vectors) == 6
        for v in vectors:
            assert len(v) == 8
            assert all(isinstance(x, float) for x in v)
            assert all(-1.0 <= x <= 1.0 for x in v)

        assert vectors[0] != vectors[5]
        assert len(vectors[1]) == 8

    def test_empty_batch_handling(self):
        provider = FakeProvider()
        vectors = provider.embed(texts=[], feature="reference_embed")
        assert vectors == []


# ==============================================================================
# Challenge 2: FrontierProvider Pre-Request Key Guard
# ==============================================================================


class TestFrontierPreRequestKeyGuard:
    """Verify key guard blocks network calls for complete_json, complete_text, embed."""

    @pytest.mark.parametrize("bad_key", [None, "", "   ", "\t\n  "])
    @respx.mock
    def test_complete_text_with_missing_or_blank_key_makes_zero_http_calls(self, settings, bad_key):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = bad_key
        settings.LLM_FRONTIER_API_STYLE = "openai"

        route = respx.post("https://api.openai.com/v1/chat/completions").respond(200)

        provider = FrontierProvider()
        with pytest.raises(AIProviderError, match="^AI provider is not configured.$"):
            provider.complete_text(
                system="sys",
                prompt="prompt",
                feature="assistant_reply",
            )

        assert route.call_count == 0

    @pytest.mark.parametrize("bad_key", [None, "", "   ", " \n "])
    @respx.mock
    def test_complete_json_with_missing_or_blank_key_makes_zero_http_calls(self, settings, bad_key):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = bad_key
        settings.LLM_FRONTIER_API_STYLE = "openai"

        route = respx.post("https://api.openai.com/v1/chat/completions").respond(200)

        provider = FrontierProvider()
        with pytest.raises(AIProviderError, match="^AI provider is not configured.$"):
            provider.complete_json(
                system="sys",
                prompt="prompt",
                schema={"type": "object"},
                feature="drawing_review",
            )

        assert route.call_count == 0

    @pytest.mark.parametrize("bad_key", [None, "", "   ", "\t"])
    @respx.mock
    def test_embed_with_missing_or_blank_key_makes_zero_http_calls(self, settings, bad_key):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = bad_key
        settings.LLM_FRONTIER_API_STYLE = "openai"

        route = respx.post("https://api.openai.com/v1/embeddings").respond(200)

        provider = FrontierProvider()
        with pytest.raises(AIProviderError, match="^AI provider is not configured.$"):
            provider.embed(
                texts=["test embedding"],
                feature="reference_embed",
            )

        assert route.call_count == 0

    @respx.mock
    def test_anthropic_complete_text_with_missing_key_makes_zero_http_calls(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.anthropic.com/v1"
        settings.LLM_FRONTIER_API_KEY = ""
        settings.LLM_FRONTIER_API_STYLE = "anthropic"

        route = respx.post("https://api.anthropic.com/v1/messages").respond(200)

        provider = FrontierProvider()
        with pytest.raises(AIProviderError, match="^AI provider is not configured.$"):
            provider.complete_text(
                system="sys",
                prompt="prompt",
                feature="drawing_review",
            )

        assert route.call_count == 0

    def test_anthropic_embed_raises_informative_error_without_network(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_API_STYLE = "anthropic"
        settings.LLM_FRONTIER_API_KEY = "dummy-ant-key"

        provider = FrontierProvider()
        with pytest.raises(AIProviderError, match="Anthropic provider does not support embeddings"):
            provider.embed(texts=["query"], feature="reference_embed")


# ==============================================================================
# Challenge 3: Image & Vision Model Switching & Payload Formatting
# ==============================================================================


class TestImageVisionModelSwitching:
    """Verify vision model selection and payload format for OpenAI and Anthropic."""

    @respx.mock
    def test_openai_vision_model_selection_and_image_url_payload(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "test-sk-12345"
        settings.LLM_FRONTIER_MODEL = "gpt-4o-mini"
        settings.LLM_FRONTIER_VISION_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        route = respx.post("https://api.openai.com/v1/chat/completions").respond(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": "Analysis complete.",
                        }
                    }
                ],
                "usage": {"prompt_tokens": 150, "completion_tokens": 30},
                "model": "gpt-4o",
            },
        )

        image_1 = b"\x89PNG\r\n\x1a\nFIRST_IMAGE"
        image_2 = b"\x89PNG\r\n\x1a\nSECOND_IMAGE"
        b64_1 = base64.b64encode(image_1).decode("ascii")
        b64_2 = base64.b64encode(image_2).decode("ascii")

        provider = FrontierProvider()
        result = provider.complete_text(
            system="Inspect engineering drawings",
            prompt="Analyze both drawings for tolerances",
            images=[image_1, image_2],
            feature="drawing_review",
        )

        assert route.call_count == 1
        req_body = json.loads(route.calls.last.request.content.decode("utf-8"))

        assert req_body["model"] == "gpt-4o"

        messages = req_body["messages"]
        assert len(messages) == 2
        assert messages[0] == {
            "role": "system",
            "content": "Inspect engineering drawings",
        }

        user_content = messages[1]["content"]
        assert isinstance(user_content, list)
        assert user_content[0] == {
            "type": "text",
            "text": "Analyze both drawings for tolerances",
        }
        assert user_content[1] == {
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{b64_1}"},
        }
        assert user_content[2] == {
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{b64_2}"},
        }

        assert result.text == "Analysis complete."
        assert result.model == "gpt-4o"
        assert result.tokens_in == 150
        assert result.tokens_out == 30

    @respx.mock
    def test_openai_empty_images_list_uses_text_model_not_vision(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "test-sk-12345"
        settings.LLM_FRONTIER_MODEL = "gpt-4o-mini"
        settings.LLM_FRONTIER_VISION_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        respx.post("https://api.openai.com/v1/chat/completions").respond(
            200,
            json={
                "choices": [{"message": {"role": "assistant", "content": "Text answer."}}],
                "usage": {"prompt_tokens": 20, "completion_tokens": 10},
                "model": "gpt-4o-mini",
            },
        )

        provider = FrontierProvider()
        provider.complete_text(
            system="System",
            prompt="Prompt without images",
            images=[],
            feature="assistant_reply",
        )

        req_body = json.loads(respx.calls.last.request.content.decode("utf-8"))
        assert req_body["model"] == "gpt-4o-mini"
        assert req_body["messages"][1]["content"] == "Prompt without images"

    @respx.mock
    def test_anthropic_vision_model_and_content_blocks_formatting(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.anthropic.com/v1"
        settings.LLM_FRONTIER_API_KEY = "ant-secret-key"
        settings.LLM_FRONTIER_MODEL = "claude-3-haiku"
        settings.LLM_FRONTIER_VISION_MODEL = "claude-3-5-sonnet"
        settings.LLM_FRONTIER_API_STYLE = "anthropic"

        route = respx.post("https://api.anthropic.com/v1/messages").respond(
            200,
            json={
                "id": "msg_anthropic_vision",
                "type": "message",
                "role": "assistant",
                "content": [{"type": "text", "text": "Anthropic drawing analysis."}],
                "model": "claude-3-5-sonnet",
                "usage": {"input_tokens": 300, "output_tokens": 50},
            },
        )

        image_bytes = b"\x89PNG\r\n\x1a\nANTHROPIC_DRAWING"
        b64_data = base64.b64encode(image_bytes).decode("ascii")

        provider = FrontierProvider()
        result = provider.complete_text(
            system="Engineering expert",
            prompt="Inspect this drawing",
            images=[image_bytes],
            feature="drawing_review",
        )

        assert route.call_count == 1
        req_body = json.loads(route.calls.last.request.content.decode("utf-8"))

        assert req_body["model"] == "claude-3-5-sonnet"
        assert req_body["system"] == "Engineering expert"

        user_content = req_body["messages"][0]["content"]
        assert len(user_content) == 2
        assert user_content[0] == {
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": "image/png",
                "data": b64_data,
            },
        }
        assert user_content[1] == {"type": "text", "text": "Inspect this drawing"}

        assert result.text == "Anthropic drawing analysis."
        assert result.tokens_in == 300
        assert result.tokens_out == 50


# ==============================================================================
# Challenge 4: Schema Retry Adversarial Scenarios
# ==============================================================================


class TestSchemaRetryAdversarialScenarios:
    """Adversarial stress-testing of complete_json schema retries and error accumulation."""

    @respx.mock
    def test_invalid_json_then_valid_schema_succeeds_with_combined_metrics(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "test-sk"
        settings.LLM_FRONTIER_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        schema = {
            "type": "object",
            "required": ["status", "count"],
            "properties": {
                "status": {"type": "string"},
                "count": {"type": "integer"},
            },
        }

        route = respx.post("https://api.openai.com/v1/chat/completions")
        route.side_effect = [
            Response(
                200,
                json={
                    "choices": [
                        {"message": {"role": "assistant", "content": "{not valid json: 123"}}
                    ],
                    "usage": {"prompt_tokens": 50, "completion_tokens": 10},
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
                                "content": json.dumps({"status": "ready", "count": 42}),
                            }
                        }
                    ],
                    "usage": {"prompt_tokens": 70, "completion_tokens": 15},
                    "model": "gpt-4o",
                },
            ),
        ]

        provider = FrontierProvider()
        result = provider.complete_json(
            system="System prompt",
            prompt="Give me status and count",
            schema=schema,
            feature="drawing_review",
        )

        assert route.call_count == 2
        assert result.data == {"status": "ready", "count": 42}
        assert result.tokens_in == 120
        assert result.tokens_out == 25
        assert result.duration_ms >= 0

        second_request_body = json.loads(route.calls[1].request.content.decode("utf-8"))
        second_prompt = second_request_body["messages"][1]["content"]
        assert "The previous response was invalid" in second_prompt

    @respx.mock
    def test_invalid_json_twice_raises_safe_error_after_exactly_two_calls(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "test-sk"
        settings.LLM_FRONTIER_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        schema = {"type": "object", "required": ["val"]}

        route = respx.post("https://api.openai.com/v1/chat/completions")
        route.side_effect = [
            Response(200, json={"choices": [{"message": {"content": "broken json 1"}}]}),
            Response(200, json={"choices": [{"message": {"content": "broken json 2"}}]}),
        ]

        provider = FrontierProvider()
        with pytest.raises(AIProviderError, match="^The AI response could not be read.$"):
            provider.complete_json(
                system="",
                prompt="Get val",
                schema=schema,
                feature="drawing_review",
            )

        assert route.call_count == 2

    @respx.mock
    def test_valid_json_but_schema_mismatch_twice_raises_safe_error_after_exactly_two_calls(
        self, settings
    ):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "test-sk"
        settings.LLM_FRONTIER_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        schema = {
            "type": "object",
            "required": ["score"],
            "properties": {"score": {"type": "integer", "minimum": 0}},
        }

        route = respx.post("https://api.openai.com/v1/chat/completions")
        route.side_effect = [
            Response(
                200,
                json={"choices": [{"message": {"content": json.dumps({"wrong_key": "abc"})}}]},
            ),
            Response(
                200,
                json={"choices": [{"message": {"content": json.dumps({"score": "not_an_int"})}}]},
            ),
        ]

        provider = FrontierProvider()
        with pytest.raises(AIProviderError, match="^The AI response could not be read.$"):
            provider.complete_json(
                system="",
                prompt="Get score",
                schema=schema,
                feature="drawing_review",
            )

        assert route.call_count == 2
        second_body = json.loads(route.calls[1].request.content.decode("utf-8"))
        user_message = [m for m in second_body["messages"] if m["role"] == "user"][0]
        assert "The previous response was invalid" in user_message["content"]

    @respx.mock
    def test_schema_mismatch_then_schema_valid_succeeds(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "test-sk"
        settings.LLM_FRONTIER_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        schema = {
            "type": "object",
            "required": ["approved"],
            "properties": {"approved": {"type": "boolean"}},
        }

        route = respx.post("https://api.openai.com/v1/chat/completions")
        route.side_effect = [
            Response(
                200,
                json={
                    "choices": [{"message": {"content": json.dumps({"approved": "yes"})}}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 5},
                },
            ),
            Response(
                200,
                json={
                    "choices": [{"message": {"content": json.dumps({"approved": True})}}],
                    "usage": {"prompt_tokens": 25, "completion_tokens": 5},
                },
            ),
        ]

        provider = FrontierProvider()
        result = provider.complete_json(
            system="",
            prompt="Is it approved?",
            schema=schema,
            feature="drawing_review",
        )

        assert route.call_count == 2
        assert result.data == {"approved": True}
        assert result.tokens_in == 35
        assert result.tokens_out == 10

    def test_markdown_code_fences_are_parsed_transparently(self):
        fenced_text = '```json\n{"decision": "reject", "reasons": ["wall thickness < 0.8mm"]}\n```'
        schema = {"type": "object", "required": ["decision"]}
        data = clean_and_parse_json(fenced_text, schema)
        assert data["decision"] == "reject"
        assert len(data["reasons"]) == 1


# ==============================================================================
# Challenge 5: Network Failure & Error Boundary Resilience
# ==============================================================================


class TestNetworkFailureAndSecurityResilience:
    """
    Verify that network exceptions and HTTP errors raise safe AIProviderError
    without leaking keys.
    """

    @respx.mock
    def test_http_timeout_raises_safe_error(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "secret-key-xyz"
        settings.LLM_FRONTIER_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        respx.post("https://api.openai.com/v1/chat/completions").mock(
            side_effect=httpx.TimeoutException("Connection timed out after 180s")
        )

        provider = FrontierProvider()
        with pytest.raises(AIProviderError) as exc_info:
            provider.complete_text(system="", prompt="test", feature="assistant_reply")

        err_msg = str(exc_info.value)
        assert "timed out" in err_msg.lower()
        assert "secret-key-xyz" not in err_msg

    @respx.mock
    def test_http_500_server_error_raises_safe_error(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "secret-key-xyz"
        settings.LLM_FRONTIER_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        respx.post("https://api.openai.com/v1/chat/completions").respond(
            500, text="Internal Server Error"
        )

        provider = FrontierProvider()
        with pytest.raises(AIProviderError) as exc_info:
            provider.complete_text(system="", prompt="test", feature="assistant_reply")

        err_msg = str(exc_info.value)
        assert "status 500" in err_msg
        assert "secret-key-xyz" not in err_msg

    @respx.mock
    def test_http_429_rate_limit_raises_safe_error(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "secret-key-xyz"
        settings.LLM_FRONTIER_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        respx.post("https://api.openai.com/v1/chat/completions").respond(
            429, text="Rate limit exceeded"
        )

        provider = FrontierProvider()
        with pytest.raises(AIProviderError) as exc_info:
            provider.complete_text(system="", prompt="test", feature="assistant_reply")

        err_msg = str(exc_info.value)
        assert "status 429" in err_msg
        assert "secret-key-xyz" not in err_msg

    @respx.mock
    def test_connection_error_raises_safe_error(self, settings):
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "secret-key-xyz"
        settings.LLM_FRONTIER_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        respx.post("https://api.openai.com/v1/chat/completions").mock(
            side_effect=httpx.ConnectError("Failed to establish a new connection")
        )

        provider = FrontierProvider()
        with pytest.raises(AIProviderError) as exc_info:
            provider.complete_text(system="", prompt="test", feature="assistant_reply")

        err_msg = str(exc_info.value)
        assert "temporarily unavailable" in err_msg.lower()
        assert "secret-key-xyz" not in err_msg


# ==============================================================================
# Challenge 6: Milestone 4 Iteration 2 Defect Remediation & Regressions
# ==============================================================================


class TestIteration2DefectRemediation:
    """Regression test suite for defects identified in Milestone 4 Iteration 1."""

    # --------------------------------------------------------------------------
    # Defect 1: Explicit None API Key
    # --------------------------------------------------------------------------
    @respx.mock
    def test_frontier_with_explicit_none_api_key_raises_error_no_http(self, settings):
        """
        settings.LLM_FRONTIER_API_KEY = None raises AIProviderError
        without raising AttributeError and makes 0 HTTP calls.
        """
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = None

        route = respx.post("https://api.openai.com/v1/chat/completions").respond(200)
        provider = FrontierProvider()
        with pytest.raises(AIProviderError, match="^AI provider is not configured.$"):
            provider.complete_text(system="", prompt="test", feature="assistant_reply")

        assert route.call_count == 0

    # --------------------------------------------------------------------------
    # Defect 2: OpenAI Null Field Responses
    # --------------------------------------------------------------------------
    @respx.mock
    def test_openai_response_with_null_content_in_complete_json_retries_and_raises(self, settings):
        """
        When upstream OpenAI returns content: None, complete_json retries once and raises
        safe AIProviderError without uncaught AttributeError.
        """
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_API_KEY = "test-sk"
        null_choice = {"message": {"role": "assistant", "content": None}}
        route = respx.post("https://api.openai.com/v1/chat/completions")
        route.side_effect = [
            Response(200, json={"choices": [null_choice], "usage": {}}),
            Response(200, json={"choices": [null_choice], "usage": {}}),
        ]
        provider = FrontierProvider()
        with pytest.raises(AIProviderError, match="^The AI response could not be read.$"):
            provider.complete_json(
                system="", prompt="hi", schema={"type": "object"}, feature="drawing_review"
            )
        assert route.call_count == 2

    @respx.mock
    def test_openai_response_with_null_message_or_usage_in_complete_text(self, settings):
        """
        When upstream OpenAI returns message: None or usage: None, it handles safely.
        """
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_API_KEY = "test-sk"
        with respx.mock:
            respx.post("https://api.openai.com/v1/chat/completions").respond(
                200, json={"choices": [{"message": None}], "usage": None}
            )
            provider = FrontierProvider()
            result = provider.complete_text(system="", prompt="hi", feature="assistant_reply")
            assert result.text == ""
            assert result.tokens_in == 0
            assert result.tokens_out == 0

    @respx.mock
    def test_openai_response_with_null_usage_block_defaults_tokens_safely(self, settings):
        """
        When usage is None (frequent in Ollama/proxies), tokens default to 0 without AttributeError.
        """
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_BASE_URL = "https://api.openai.com/v1"
        settings.LLM_FRONTIER_API_KEY = "test-sk"
        settings.LLM_FRONTIER_MODEL = "gpt-4o"
        settings.LLM_FRONTIER_API_STYLE = "openai"

        respx.post("https://api.openai.com/v1/chat/completions").respond(
            200,
            json={
                "choices": [{"message": {"role": "assistant", "content": "Valid answer."}}],
                "usage": None,
                "model": "gpt-4o",
            },
        )

        provider = FrontierProvider()
        result = provider.complete_text(system="", prompt="test", feature="assistant_reply")
        assert result.text == "Valid answer."
        assert result.tokens_in == 0
        assert result.tokens_out == 0

    # --------------------------------------------------------------------------
    # Defect 3: Image Types (bytes, path, base64, data URI)
    # --------------------------------------------------------------------------
    @respx.mock
    def test_frontier_images_accepts_file_path_and_base64_string(self, settings, tmp_path):
        """
        images parameter accepts raw bytes, existing image file path, or base64 string
        without raising TypeError. Nonexistent paths raise safe AIProviderError.
        """
        settings.LLM_PROVIDER = "frontier"
        settings.LLM_FRONTIER_API_KEY = "test-sk"
        raw_img = b"\x89PNG\r\n\x1a\nREAL_IMAGE"
        expected_b64 = base64.b64encode(raw_img).decode("ascii")

        # Create temporary image file
        img_file = tmp_path / "sheet.png"
        img_file.write_bytes(raw_img)

        route = respx.post("https://api.openai.com/v1/chat/completions").respond(
            200, json={"choices": [{"message": {"content": "ok"}}]}
        )
        provider = FrontierProvider()

        # Pass file path string
        provider.complete_text(
            system="", prompt="p", images=[str(img_file)], feature="drawing_review"
        )
        req1 = json.loads(route.calls[-1].request.content)
        assert expected_b64 in req1["messages"][-1]["content"][1]["image_url"]["url"]

        # Pass raw base64 string
        provider.complete_text(
            system="", prompt="p", images=[expected_b64], feature="drawing_review"
        )
        req2 = json.loads(route.calls[-1].request.content)
        assert expected_b64 in req2["messages"][-1]["content"][1]["image_url"]["url"]

        # Pass data URI string
        data_uri = f"data:image/png;base64,{expected_b64}"
        provider.complete_text(system="", prompt="p", images=[data_uri], feature="drawing_review")
        req3 = json.loads(route.calls[-1].request.content)
        assert expected_b64 in req3["messages"][-1]["content"][1]["image_url"]["url"]

        # Pass nonexistent path -> raises AIProviderError safely
        with pytest.raises(AIProviderError, match="Invalid image input"):
            provider.complete_text(
                system="", prompt="p", images=["nonexistent/sheet.png"], feature="drawing_review"
            )

    # --------------------------------------------------------------------------
    # Defect 4: clean_and_parse_json Robustness
    # --------------------------------------------------------------------------
    def test_clean_and_parse_json_none_and_empty(self):
        """
        clean_and_parse_json raises JSONDecodeError on text=None or empty string,
        and cleanly parses standard markdown code fences.
        """
        with pytest.raises(json.JSONDecodeError):
            clean_and_parse_json(None, {})

        with pytest.raises(json.JSONDecodeError):
            clean_and_parse_json("   ", {})

        with pytest.raises(json.JSONDecodeError):
            clean_and_parse_json(12345, {})  # type: ignore

        sample = '```json\n{"ok": true}\n```'
        parsed = clean_and_parse_json(sample, {"type": "object", "required": ["ok"]})
        assert parsed == {"ok": True}
